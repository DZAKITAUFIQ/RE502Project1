import json
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker, MarkerArray
from std_msgs.msg import String
from robot_lapangan.layout import (FIELD, BALL_R, GREEN_BALLS, RED_BALLS,
                                   FINISH_BALLS, FINISH_COLOR, BOXES, BOX_SIZE,
                                   LABEL, WAYPOINTS)

RGB = {'red': (0.9, 0.1, 0.1), 'green': (0.1, 0.8, 0.1), 'blue': (0.1, 0.25, 0.95)}


class FieldMarkers(Node):
    def __init__(self):
        super().__init__('field_markers')
        self.pub = self.create_publisher(MarkerArray, '/field_markers', 1)
        self.boxpos = {}
        self.create_subscription(String, '/box_positions', self.on_boxes, 10)
        self.led = {'blue': False, 'green': False}
        self.create_subscription(String, '/led_state', self.on_led, 10)
        self.create_timer(0.5, self.tick)

    def on_led(self, msg):
        try:
            self.led = json.loads(msg.data)
        except ValueError:
            pass

    def on_boxes(self, msg):
        try:
            self.boxpos = json.loads(msg.data)
        except ValueError:
            pass

    def mk(self, i, typ, x, y, z, sx, sy, sz, rgb):
        m = Marker()
        m.header.frame_id = 'map'
        m.ns = 'lapangan'
        m.id = i
        m.type = typ
        m.action = Marker.ADD
        m.pose.position.x = float(x)
        m.pose.position.y = float(y)
        m.pose.position.z = float(z)
        m.pose.orientation.w = 1.0
        m.scale.x, m.scale.y, m.scale.z = float(sx), float(sy), float(sz)
        m.color.r, m.color.g, m.color.b = rgb
        m.color.a = 1.0
        return m

    def tick(self):
        a = MarkerArray()
        i = 0
        a.markers.append(self.mk(i, Marker.CUBE, 0, 0, -0.001, FIELD, FIELD, 0.002,
                                 (0.85, 0.85, 0.85)))
        d = 2 * BALL_R
        balls = ([(p, 'green') for p in GREEN_BALLS] + [(p, 'red') for p in RED_BALLS]
                 + [(p, FINISH_COLOR) for p in FINISH_BALLS])
        for (x, y), c in balls:
            i += 1
            a.markers.append(self.mk(i, Marker.SPHERE, x, y, BALL_R, d, d, d, RGB[c]))
        for b in BOXES:
            i += 1
            bx, by = self.boxpos.get(b['name'], (b['x'], b['y']))
            a.markers.append(self.mk(i, Marker.CUBE, bx, by, BOX_SIZE[2] / 2,
                                     *BOX_SIZE, RGB[b['color']]))
            i += 1
            t = self.mk(i, Marker.TEXT_VIEW_FACING, bx, by, 0.10, 0, 0, 0.05,
                        (0.0, 0.0, 0.0))
            t.text = LABEL[b['color']]
            a.markers.append(t)
        for c, x, nama in (('blue', -0.30, 'BIRU'), ('green', 0.30, 'HIJAU')):
            on = bool(self.led.get(c, False))
            if c == 'blue':
                rgb = (0.1, 0.35, 1.0) if on else (0.05, 0.07, 0.2)
            else:
                rgb = (0.1, 1.0, 0.2) if on else (0.03, 0.2, 0.06)
            i += 1
            a.markers.append(self.mk(i, Marker.SPHERE, x, -0.88, 0.05, 0.10, 0.10, 0.10, rgb))
            i += 1
            t = self.mk(i, Marker.TEXT_VIEW_FACING, x, -0.88, 0.11, 0, 0, 0.045,
                        (1.0, 1.0, 1.0))
            t.text = f"{nama} {'ON' if on else 'OFF'}"
            a.markers.append(t)
        self.pub.publish(a)


def main():
    rclpy.init()
    rclpy.spin(FieldMarkers())


if __name__ == '__main__':
    main()
