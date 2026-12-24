import json
import math
import os
import time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64, String
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
from robot_lapangan.layout import LEGS, BOXES

LED_ON = 0.025


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def make_detector():
    ar = cv2.aruco
    dic = ar.getPredefinedDictionary(ar.DICT_4X4_50)
    if hasattr(ar, 'ArucoDetector'):
        return ar.ArucoDetector(dic, ar.DetectorParameters()).detectMarkers
    par = ar.DetectorParameters_create()
    return lambda g: ar.detectMarkers(g, dic, parameters=par)


def build_path(pts, d, step=0.01):
    """Kurva Hermite lewat semua titik, arah hadap di tiap titik = d."""
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        mx, my = d[0] * L, d[1] * L
        n = max(2, int(L / step))
        for i in range(n):
            s = i / n
            h00 = 2 * s**3 - 3 * s**2 + 1
            h10 = s**3 - 2 * s**2 + s
            h01 = -2 * s**3 + 3 * s**2
            h11 = s**3 - s**2
            out.append((h00 * a[0] + (h10 + h11) * mx + h01 * b[0],
                        h00 * a[1] + (h10 + h11) * my + h01 * b[1]))
    out.append(tuple(pts[-1]))
    return out


class Navigator(Node):
    def __init__(self):
        super().__init__('aruco_navigator')
        defaults = dict(marker_id=0, cam_height=2.2, marker_height=0.1367, hfov=1.2,
                        yaw_offset=0.0, marker_back=0.02, v_max=0.08, w_max=0.8,
                        k_ang=2.0, lookahead=0.10, goal_tol=0.03, led_radius=0.20,
                        drive=True, detect_boxes=True, box_height=0.05,
                        box_min_area=600)
        for k, v in defaults.items():
            self.declare_parameter(k, v)
        self.detect = make_detector()
        self.paths = [build_path(l['pts'], l['dir']) for l in LEGS]
        self.cmd = self.create_publisher(Twist, '/cmd_vel', 10)
        self.led_pub = {'blue': self.create_publisher(Float64, '/led_blue/cmd_pos', 10),
                        'green': self.create_publisher(Float64, '/led_green/cmd_pos', 10)}
        self.create_subscription(Image, '/overhead_camera/image_raw', self.on_image,
                                 qos_profile_sensor_data)
        self.state, self.leg, self.pi = 'TURN', 0, 0
        self.led = {'blue': False, 'green': False}
        self.done_boxes = set()
        self.n = 0
        self.snap_dir = os.path.expanduser('~/sim_ws/foto_balok')
        os.makedirs(self.snap_dir, exist_ok=True)
        self.pause_left = 0
        self.box_pos = {b['name']: (b['x'], b['y']) for b in BOXES}
        self.box_seen = set()
        self.box_log = {}
        self.box_pub = self.create_publisher(String, '/box_positions', 10)
        self.led_state_pub = self.create_publisher(String, '/led_state', 10)
        self.tfb = TransformBroadcaster(self)
        self.tgt = None          # (x, y, yaw) terbaru dari kamera
        self.sm = None           # (x, y, yaw) yang ditampilkan
        self.last_stamp = None
        self.create_timer(0.02, self.smooth_tick)
        self.dbg_pub = self.create_publisher(Image, '/aruco/debug_image', 1)
        self.snap_queue = []
        self.get_logger().info('Navigator siap, menunggu marker ArUco...')

    def p(self, k):
        return self.get_parameter(k).value

    def send(self, v, w):
        if not self.p('drive'):
            return
        t = Twist()
        t.linear.x, t.angular.z = float(v), float(w)
        self.cmd.publish(t)

    def publish_leds(self):
        if not self.p('drive'):
            return
        for c, pub in self.led_pub.items():
            pub.publish(Float64(data=LED_ON if self.led[c] else 0.0))

    def control(self, cx, cy, yaw):
        if self.state == 'DONE':
            return 0.0, 0.0

        if self.state == 'TURN':
            d = LEGS[self.leg]['dir']
            err = wrap(math.atan2(d[1], d[0]) - yaw)
            if abs(err) < 0.06:
                self.state = 'DRIVE'
                return 0.0, 0.0
            w = clamp(1.5 * err, -0.8, 0.8)
            if abs(w) < 0.30:
                w = math.copysign(0.30, err)
            return 0.0, w

        path = self.paths[self.leg]
        best, bd = self.pi, 1e9
        for i in range(self.pi, min(self.pi + 30, len(path))):
            dd = math.hypot(path[i][0] - cx, path[i][1] - cy)
            if dd < bd:
                bd, best = dd, i
        self.pi = best

        end = path[-1]
        dist_end = math.hypot(end[0] - cx, end[1] - cy)
        if self.pi >= len(path) - 8 and dist_end < self.p('goal_tol'):
            self.get_logger().info(f'Ruas {self.leg + 1} selesai')
            self.leg += 1
            self.pi = 0
            if self.leg >= len(LEGS):
                self.state = 'DONE'
                self.led['blue'] = True
                self.get_logger().info(
                    f"FINISH! LED biru={self.led['blue']} hijau={self.led['green']}")
            else:
                self.state = 'TURN'
            return 0.0, 0.0

        j, acc = self.pi, 0.0
        while j < len(path) - 1 and acc < self.p('lookahead'):
            acc += math.hypot(path[j + 1][0] - path[j][0], path[j + 1][1] - path[j][1])
            j += 1
        tx, ty = path[j]
        err = wrap(math.atan2(ty - cy, tx - cx) - yaw)
        w = clamp(self.p('k_ang') * err, -self.p('w_max'), self.p('w_max'))
        v = 0.0 if abs(err) > 0.8 else self.p('v_max') * max(0.0, math.cos(err))
        v = min(v, max(0.03, dist_end))
        return v, w

    def save_snapshot(self, img, corners, ids, name):
        out = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(out, corners, ids)
        txt = f"{name}  LED biru={int(self.led['blue'])} hijau={int(self.led['green'])}"
        cv2.putText(out, txt, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        path = os.path.join(self.snap_dir, name + '.jpg')
        cv2.imwrite(path, out)
        self.get_logger().info(f'FOTO tersimpan: {path}')

    def pub_vis(self, img, corners, ids, cx, cy, yaw, msg):
        H, W = img.shape[:2]
        dbg = img.copy()
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(dbg, corners, ids)
        f = (W / 2) / math.tan(self.p('hfov') / 2)
        Zb = self.p('cam_height') - self.p('box_height')
        for b in BOXES:
            if b['name'] in self.box_seen:
                bx, by = self.box_pos[b['name']]
                pp = (int(W / 2 + bx / Zb * f), int(H / 2 - by / Zb * f))
                cv2.circle(dbg, pp, 6, (255, 255, 0), -1)
                lab = {'blue': 'biru', 'green': 'hijau'}[b['color']]
                cv2.putText(dbg, lab, (pp[0] + 8, pp[1] - 8),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        txt = (f"x={cx:.2f} y={cy:.2f} yaw={math.degrees(yaw):.0f} "
               f"B={int(self.led['blue'])} G={int(self.led['green'])}")
        cv2.putText(dbg, txt, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        dbg = cv2.resize(dbg, (W // 2, H // 2))
        m = Image()
        m.header = msg.header
        m.height, m.width = dbg.shape[0], dbg.shape[1]
        m.encoding = 'rgb8'
        m.step = m.width * 3
        m.data = dbg.tobytes()
        self.dbg_pub.publish(m)

    def pub_tf(self, cx, cy, yaw, msg):
        self.tgt = (cx, cy, yaw)
        self.last_stamp = msg.header.stamp

    def smooth_tick(self):
        if self.tgt is None:
            return
        if self.sm is None:
            self.sm = self.tgt
        a = 0.25   # makin kecil makin halus tapi makin tertinggal
        x, y, yw = self.sm
        tx, ty, tyw = self.tgt
        x += a * (tx - x)
        y += a * (ty - y)
        yw = wrap(yw + a * wrap(tyw - yw))
        self.sm = (x, y, yw)
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'map'
        t.child_frame_id = 'base_footprint'
        t.transform.translation.x = float(x)
        t.transform.translation.y = float(y)
        t.transform.translation.z = 0.0
        t.transform.rotation.z = math.sin(yw / 2)
        t.transform.rotation.w = math.cos(yw / 2)
        self.tfb.sendTransform(t)

    def update_boxes(self, img, cx, cy):
        H, W = img.shape[:2]
        f = (W / 2) / math.tan(self.p('hfov') / 2)
        Zb = self.p('cam_height') - self.p('box_height')
        Zr = self.p('cam_height') - 0.07
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        ranges = {'blue': ((100, 150, 60), (130, 255, 255)),
                  'green': ((45, 150, 60), (75, 255, 255))}
        rpx = int(W / 2 + cx / Zr * f)
        rpy = int(H / 2 - cy / Zr * f)
        rr = int(0.15 / Zr * f)
        kernel = np.ones((3, 3), np.uint8)
        blobs = {}
        for c, (lo, hi) in ranges.items():
            m = cv2.inRange(hsv, np.array(lo, np.uint8), np.array(hi, np.uint8))
            cv2.circle(m, (rpx, rpy), rr, 0, -1)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, kernel)
            cs = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[-2]
            lst = []
            for ct in cs:
                if cv2.contourArea(ct) < self.p('box_min_area'):
                    continue
                M = cv2.moments(ct)
                if M['m00'] == 0:
                    continue
                px, py = M['m10'] / M['m00'], M['m01'] / M['m00']
                lst.append(((px - W / 2) / f * Zb, -(py - H / 2) / f * Zb))
            blobs[c] = lst

        for b in BOXES:
            name, c = b['name'], b['color']
            ox, oy = self.box_pos[name]
            if math.hypot(cx - ox, cy - oy) < 0.22:
                continue
            best, bd = None, 0.30
            for bx, by in blobs[c]:
                d = math.hypot(bx - ox, by - oy)
                if d < bd:
                    bd, best = d, (bx, by)
            if best is None:
                self.get_logger().warn(
                    f'Balok {name} tidak terlihat, pakai posisi terakhir',
                    throttle_duration_sec=10.0)
                continue
            if name not in self.box_seen:
                nx, ny = best
                self.box_seen.add(name)
                self.box_log[name] = best
                self.get_logger().info(f'Balok {name} ({c}) terdeteksi di x={nx:.3f} y={ny:.3f}')
            else:
                nx = ox + 0.3 * (best[0] - ox)
                ny = oy + 0.3 * (best[1] - oy)
                lx, ly = self.box_log[name]
                if math.hypot(nx - lx, ny - ly) > 0.03:
                    self.box_log[name] = (nx, ny)
                    self.get_logger().info(f'Balok {name} ({c}) bergeser ke x={nx:.3f} y={ny:.3f}')
            self.box_pos[name] = (nx, ny)
        self.box_pub.publish(String(data=json.dumps(
            {k: [v[0], v[1]] for k, v in self.box_pos.items()})))

    def on_image(self, msg):
        self.n += 1
        if msg.encoding != 'rgb8':
            self.get_logger().error(f'Encoding {msg.encoding} tidak didukung', once=True)
            return
        W, H = msg.width, msg.height
        img = np.frombuffer(msg.data, np.uint8).reshape(H, W, 3)
        corners, ids, _ = self.detect(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY))

        for item in list(self.snap_queue):
            if self.n >= item[0]:
                self.save_snapshot(img, corners, ids, item[1])
                self.snap_queue.remove(item)

        found = None
        if ids is not None:
            for c, i in zip(corners, ids.flatten()):
                if int(i) == self.p('marker_id'):
                    found = c.reshape(4, 2)
        if found is None:
            self.send(0.0, 0.0)
            if self.n % 30 == 0:
                self.get_logger().warn('Marker tidak terdeteksi')
            return

        Z = self.p('cam_height') - self.p('marker_height')
        f = (W / 2) / math.tan(self.p('hfov') / 2)
        ctr = found.mean(axis=0)
        x = (ctr[0] - W / 2) / f * Z
        y = -(ctr[1] - H / 2) / f * Z
        d = found[1] - found[0]
        yaw = wrap(math.atan2(-d[1], d[0]) + self.p('yaw_offset'))

        # marker ada di belakang pusat robot -> geser ke pusat robot
        cx = x + self.p('marker_back') * math.cos(yaw)
        cy = y + self.p('marker_back') * math.sin(yaw)

        if self.n % 30 == 0:
            self.get_logger().info(
                f'pusat x={cx:.3f} y={cy:.3f} yaw={math.degrees(yaw):.1f} deg '
                f'[ruas {self.leg + 1} {self.state}]')

        if self.p('detect_boxes') and self.n % 5 == 0:
            self.update_boxes(img, cx, cy)

        for b in BOXES:
            if (b['trigger'] == 'near' and b['name'] not in self.done_boxes
                    and math.hypot(cx - self.box_pos[b['name']][0],
                                   cy - self.box_pos[b['name']][1]) < self.p('led_radius')):
                self.done_boxes.add(b['name'])
                self.led[b['color']] = True
                self.get_logger().info(f"Sampai balok {b['color']} -> LED {b['color']} ON")
                self.pause_left = 40
                self.snap_queue.append((self.n + 20,
                    f"balok_{b['color']}_{b['name']}_{time.strftime('%H%M%S')}"))

        if self.n % 3 == 0:
            self.pub_vis(img, corners, ids, cx, cy, yaw, msg)
        self.pub_tf(cx, cy, yaw, msg)
        was_done = self.state == 'DONE'
        if self.pause_left > 0:
            self.pause_left -= 1
            v, w = 0.0, 0.0
        else:
            v, w = self.control(cx, cy, yaw)
        if self.state == 'DONE' and not was_done:
            self.snap_queue.append((self.n + 20, f"FINISH_{time.strftime('%H%M%S')}"))
        self.send(v, w)
        self.publish_leds()
        self.led_state_pub.publish(String(data=json.dumps(self.led)))


def main():
    rclpy.init()
    rclpy.spin(Navigator())


if __name__ == '__main__':
    main()
