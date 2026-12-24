# RET502-Project-1
# RET502 - Project 1: Robot Lapangan dengan Navigasi Marker ArUco

Dokumentasi Project 1 (Tugas Mid) mata kuliah **RET502 - Arsitektur Sistem Robot Cerdas**.

| | |
|---|---|
| **Nama** | Dzaki Taufiqurrahman |
| **NIM** | 4222411060 |
| **Kelas/Prodi** | Robotika Malam B |
| **Dosen** | Ryan Satria Wijaya, S.Tr.T., M.Tr.T. |

## Daftar Isi
1. [Deskripsi Project](#1-deskripsi-project)
2. [Tujuan](#2-tujuan)
3. [Spesifikasi dan Teknologi](#3-spesifikasi-dan-teknologi)
4. [Struktur Folder](#4-struktur-folder)
5. [Penjelasan Program](#5-penjelasan-program)
6. [Cara Instalasi](#6-cara-instalasi)
7. [Cara Menjalankan](#7-cara-menjalankan)
8. [Dokumentasi Hasil](#8-dokumentasi-hasil)
9. [Kendala dan Solusi](#9-kendala-dan-solusi)
10. [Kesimpulan](#10-kesimpulan)

## 1. Deskripsi Project
Project ini adalah paket ROS 2 bernama `robot_lapangan`. Isinya sebuah robot
beroda yang dijalankan di simulasi lapangan menggunakan Gazebo Sim. Lapangan
berukuran persegi panjang, dibagi menjadi empat area, dan berisi bola merah,
bola hijau, serta beberapa balok berwarna.

Robot dilengkapi sensor IMU dan kamera atas (*overhead camera*). Sebuah marker
ArUco dipasang pada robot dan di lapangan sebagai penanda posisi. Node Python
`aruco_navigator` memakai marker tersebut untuk membantu navigasi robot.
(VERIFIKASI: sesuaikan cara kerja navigasinya)

## 2. Tujuan
- Membuat model robot dan lapangan uji dalam simulasi.
- Menyiapkan marker ArUco sebagai penanda posisi.
- Menghubungkan simulasi Gazebo dengan ROS 2 melalui `ros_gz_bridge`.
- Membuat program navigasi robot berbasis marker ArUco.
- Mendokumentasikan project di GitHub secara rapi.

## 3. Spesifikasi dan Teknologi
| Komponen | Keterangan |
|---|---|
| OS | Ubuntu 24.04 LTS |
| Framework | ROS 2 Jazzy |
| Build system | colcon (ament_python) |
| Bahasa | Python |
| Simulator | Gazebo Sim (world format SDF) |
| Jembatan Gazebo-ROS | ros_gz_bridge |
| Model robot | URDF/Xacro |
| Visualisasi | RViz2 |
| Sensor | Kamera atas, IMU |
| Penanda | Marker ArUco |

## 4. Struktur Folder
```
robot_lapangan_ws/
├── docs/                  # screenshot dokumentasi hasil
└── src/
    └── robot_lapangan/
        ├── launch/        # file launch (display, rviz, sim)
        ├── meshes/        # model 3D dan tekstur marker ArUco
        ├── robot_lapangan/# kode Python (node dan generator)
        ├── rviz/          # konfigurasi tampilan RViz
        ├── urdf/          # deskripsi robot (xacro)
        ├── worlds/        # dunia/lapangan simulasi (SDF)
        ├── test/          # uji gaya kode bawaan ROS 2
        ├── package.xml    # metadata dan dependensi paket
        └── setup.py       # konfigurasi instalasi paket
```

## 5. Penjelasan Program

### 5.1 Launch file (`launch/`)
| File | Fungsi |
|---|---|
| `display.launch.py` | Menampilkan model robot saja (VERIFIKASI) |
| `rviz.launch.py` | Membuka RViz2 dengan konfigurasi yang sudah disiapkan |
| `sim.launch.py` | Menjalankan simulasi lengkap: lapangan, robot, dan jembatan topik (VERIFIKASI) |

### 5.2 Model robot dan lingkungan
| File | Fungsi |
|---|---|
| `urdf/robot.urdf.xacro` | Mendefinisikan bentuk, link, joint, dan sensor robot |
| `worlds/lapangan.sdf` | Mendefinisikan lapangan, dinding, bola, dan balok |
| `meshes/aruco_marker.*` | Model 3D (`.obj`, `.mtl`) dan gambar (`.png`) marker ArUco |
| `rviz/lapangan.rviz` | Tampilan RViz untuk robot beserta lapangan |
| `rviz/robot_only.rviz` | Tampilan RViz untuk robot saja |

### 5.3 Program Python (`robot_lapangan/`)
| File | Fungsi |
|---|---|
| `aruco_navigator.py` | Node utama navigasi berbasis marker ArUco (VERIFIKASI) |
| `field_markers.py` | Mengatur penempatan marker di lapangan (VERIFIKASI) |
| `gen_marker.py` | Membuat gambar marker ArUco (VERIFIKASI) |
| `layout.py` | Menyimpan tata letak/koordinat objek di lapangan (VERIFIKASI) |
| `make_world.py` | Membuat file world SDF dari tata letak (VERIFIKASI) |

### 5.4 Topik ROS 2 yang tersedia
Daftar ini diambil dari `ros2 topic list` saat simulasi berjalan.

| Topik | Fungsi |
|---|---|
| `/cmd_vel` | Perintah kecepatan untuk menggerakkan robot |
| `/odom` | Odometri (perkiraan posisi robot) |
| `/imu` | Data sensor IMU (`sensor_msgs/msg/Imu`) |
| `/overhead_camera/image_raw` | Gambar dari kamera atas (`sensor_msgs/msg/Image`) |
| `/led_blue/cmd_pos`, `/led_green/cmd_pos` | Perintah posisi untuk balok biru dan hijau |
| `/joint_states`, `/robot_description` | Status sendi dan deskripsi model robot |
| `/tf`, `/tf_static` | Hubungan posisi antar bagian robot |
| `/clock` | Waktu simulasi |

### 5.5 Alur kerja sistem
```
Gazebo Sim  ->  ros_gz_bridge  ->  topik ROS 2 (kamera, IMU, odom)
Kamera atas ->  aruco_navigator  ->  /cmd_vel  ->  robot bergerak
```
(VERIFIKASI: sesuaikan dengan kode yang sebenarnya)

## 6. Cara Instalasi
```bash
git clone git@github.com:Ainur-ID/RET502-Project-1.git robot_lapangan_ws
cd robot_lapangan_ws
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build
source install/setup.bash
```

## 7. Cara Menjalankan
```bash
source /opt/ros/jazzy/setup.bash
source ~/Kuliah/robot_lapangan_ws/install/setup.bash

# Simulasi lengkap
ros2 launch robot_lapangan sim.launch.py

# Hanya menampilkan model robot
ros2 launch robot_lapangan display.launch.py

# Hanya membuka RViz
ros2 launch robot_lapangan rviz.launch.py
```
(VERIFIKASI: pastikan perintah ini sesuai kenyataan)

Untuk memeriksa topik di terminal lain (jangan lupa `source` dulu):
```bash
ros2 topic list
ros2 topic hz /overhead_camera/image_raw
ros2 topic echo /imu --once
```

## 8. Dokumentasi Hasil

### 8.1 Lapangan dan robot di Gazebo
![Simulasi Gazebo](docs/01-simulasi-gazebo.png)

*Gambar 1. Lapangan simulasi (world `lapangan`) berisi bola merah dan hijau,
balok berwarna, dan dinding di sekelilingnya. Robot berada di bagian atas lapangan.*

### 8.2 Daftar topik ROS 2
![Daftar topik](docs/02-daftar-topik.png)

*Gambar 2. Kiri: simulasi berjalan. Kanan: `ros2 topic list`. Sebelum simulasi
jalan hanya ada 2 topik bawaan, setelah jalan muncul topik robot seperti
`/cmd_vel`, `/odom`, `/imu`, dan `/overhead_camera/image_raw`.*

### 8.3 Frekuensi kamera
![Frekuensi kamera](docs/03-frekuensi-kamera.png)

*Gambar 3. Hasil `ros2 topic hz /overhead_camera/image_raw`. Kamera atas
mengirim gambar dengan laju rata-rata sekitar 6 Hz.*

### 8.4 Data IMU
![Data IMU](docs/04-data-imu.png)

*Gambar 4. Hasil `ros2 topic echo /imu --once`. Data IMU berhasil terbaca dengan
`frame_id` `imu_link`. Nilai orientasi mendekati nol dengan `w = 1.0`, artinya
robot dalam keadaan diam dan rata.*

### 8.5 Informasi topik
![Info topik](docs/05-info-topik.png)

*Gambar 5. Hasil `ros2 topic info --verbose`. Topik `/overhead_camera/image_raw`
(tipe `sensor_msgs/msg/Image`) dan `/imu` (tipe `sensor_msgs/msg/Imu`) dipublikasikan
oleh `ros_gz_bridge`. Topik kamera juga dibaca oleh `rviz`.*

## 9. Kendala dan Solusi
| Kendala | Solusi |
|---|---|
| Belum terbiasa dengan fungsi tiap fitur Git dan GitHub | Mempelajari alur dasar `git add`, `git commit`, `git push`, dan `git pull` secara bertahap |
| Bingung memilih antara autentikasi token dan SSH key | Token (PAT) mudah disiapkan tetapi bisa kedaluwarsa dan harus diganti. SSH key dibuat sekali dan tidak kedaluwarsa, sehingga dipilih SSH key |
| Hasil project beberapa kali tidak terbarui di GitHub | Push ditolak karena repo GitHub sudah berisi commit awal yang belum ada di lokal. Diselesaikan dengan `git pull --no-rebase --allow-unrelated-histories` lalu `git push`. Selalu cek `git status` sebelum menganggap upload berhasil |
| `ros2 topic list` hanya menampilkan `/parameter_events` dan `/rosout` | Terminal belum di-`source`. Jalankan `source /opt/ros/jazzy/setup.bash` dan `source install/setup.bash` di setiap terminal baru |
| Muncul peringatan `gz_frame_id` di terminal Gazebo | Hanya peringatan (warning), bukan error. Simulasi tetap berjalan normal |

## 10. Kesimpulan
TODO: 2-3 kalimat setelah kode diverifikasi.
