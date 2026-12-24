import os
from layout import *

COL = {'red': (0.9, 0.1, 0.1), 'green': (0.1, 0.8, 0.1),
       'blue': (0.1, 0.25, 0.95), 'floor': (0.85, 0.85, 0.85), 'gray': (0.4, 0.4, 0.4)}


def mat(c):
    r, g, b = COL[c]
    return f'<material><ambient>{r} {g} {b} 1</ambient><diffuse>{r} {g} {b} 1</diffuse></material>'


def box(name, x, y, z, sx, sy, sz, c):
    g = f'<geometry><box><size>{sx} {sy} {sz}</size></box></geometry>'
    return (f'<model name="{name}"><static>true</static><pose>{x} {y} {z} 0 0 0</pose><link name="l">'
            f'<collision name="c">{g}</collision><visual name="v">{g}{mat(c)}</visual></link></model>')


def ball(name, x, y, c):
    g = f'<geometry><sphere><radius>{BALL_R}</radius></sphere></geometry>'
    return (f'<model name="{name}"><static>true</static><pose>{x} {y} {BALL_R} 0 0 0</pose><link name="l">'
            f'<collision name="c">{g}</collision><visual name="v">{g}{mat(c)}</visual></link></model>')


parts = [box('lantai', 0, 0, -0.005, FIELD, FIELD, 0.01, 'floor')]
w = FIELD / 2 + 0.01
parts += [box('dinding_kanan', w, 0, 0.025, 0.02, FIELD + 0.04, 0.05, 'gray'),
          box('dinding_kiri', -w, 0, 0.025, 0.02, FIELD + 0.04, 0.05, 'gray'),
          box('dinding_atas', 0, w, 0.025, FIELD + 0.04, 0.02, 0.05, 'gray'),
          box('dinding_bawah', 0, -w, 0.025, FIELD + 0.04, 0.02, 0.05, 'gray')]
parts += [ball(f'bola_hijau_{i}', x, y, 'green') for i, (x, y) in enumerate(GREEN_BALLS)]
parts += [ball(f'bola_merah_{i}', x, y, 'red') for i, (x, y) in enumerate(RED_BALLS)]
parts += [ball(f'bola_finish_{i}', x, y, FINISH_COLOR) for i, (x, y) in enumerate(FINISH_BALLS)]
parts += [box(f"balok_{b['name']}", b['x'], b['y'], BOX_SIZE[2] / 2, *BOX_SIZE, b['color']) for b in BOXES]

camera = '''
<model name="overhead_camera"><static>true</static><pose>0 0 1.6 0 1.5708 1.5708</pose>
  <link name="overhead_camera_link">
    <visual name="v"><geometry><box><size>0.03 0.09 0.03</size></box></geometry>
      <material><ambient>0.05 0.05 0.05 1</ambient><diffuse>0.05 0.05 0.05 1</diffuse></material></visual>
    <sensor name="logitech_cam" type="camera">
      <always_on>true</always_on><update_rate>30</update_rate>
      <topic>/overhead_camera/image_raw</topic>
      <gz_frame_id>overhead_camera_link</gz_frame_id>
      <camera>
        <horizontal_fov>1.0</horizontal_fov>
        <image><width>960</width><height>960</height><format>R8G8B8</format></image>
        <clip><near>0.1</near><far>10</far></clip>
      </camera>
    </sensor>
  </link>
</model>'''

sdf = f'''<?xml version="1.0"?>
<sdf version="1.9">
<world name="lapangan">
  <physics name="1ms" type="ignored"><max_step_size>0.001</max_step_size><real_time_factor>1.0</real_time_factor></physics>
  <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
  <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
  <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
  <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
  <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"/>
  <scene><ambient>0.7 0.7 0.7 1</ambient><background>0.25 0.25 0.25 1</background><shadows>false</shadows></scene>
  <light type="directional" name="sun"><cast_shadows>false</cast_shadows><pose>0 0 5 0 0 0</pose>
    <diffuse>0.9 0.9 0.9 1</diffuse><specular>0.2 0.2 0.2 1</specular><direction>-0.2 0.2 -1</direction></light>
  {''.join(parts)}
  {camera}
</world></sdf>'''

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'worlds', 'lapangan.sdf')
open(out, 'w').write(sdf)
print('world ditulis ke', out)
