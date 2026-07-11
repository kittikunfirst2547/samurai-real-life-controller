# Samurai Real-Life Controller

เล่น Roblox เกมซามูไรด้วยท่าทางผ่านเว็บแคม โดยยังใช้ `WASD` และเมาส์สำหรับเดิน/หมุนกล้องเอง เพื่อให้เล่นจริงได้เสถียรกว่า full body control

## Mapping

| ท่าทาง | ส่ง input |
| --- | --- |
| ฟันมือขวาเร็ว | `M1` Light Attack |
| เหยียด/ฟันมือขวากว้าง | `M2` Heavy Attack |
| ยกการ์ดสั้น | `F` Parry |
| ยกการ์ดค้าง | Hold `F` Block |
| ย่อตัวเร็ว | `Q` Dodge |
| ยืดมือซ้าย | `T` Lock to Enemy |
| มือไขว้ใกล้อก | `Ctrl` Mouse Lock toggle |
| ยืดตัวขึ้น/กระโดด | `Space` Jump |
| ยกสองมือเหนือหัว | `R` Ultimate |

## Install

ต้องใช้ Windows, Python 3.10+, webcam, และ Roblox เปิดอยู่

```powershell
python -m pip install -r requirements.txt
python -m samurai_controller.app --check
python -m samurai_controller.app
```

## ใช้งาน

1. เปิด Roblox และเข้าเกมซามูไร
2. รันแอปด้วยคำสั่งด้านบน
3. เริ่มจาก `DRY-RUN` เพื่อดู log ว่าท่าติดถูกไหม
4. กด `T` เพื่อสลับเป็น `LIVE`
5. คลิกให้หน้าต่าง Roblox เป็นหน้าต่าง active ก่อนเล่น

Hotkeys:

- `T`: สลับ `DRY-RUN` / `LIVE`
- `R`: reset logic/cooldowns
- `Esc`: ออก

## Safety

แอปนี้ส่งเฉพาะ keyboard/mouse input ปกติ ไม่แก้ Roblox, ไม่อ่าน memory, และไม่ bypass anti-cheat. ค่าเริ่มต้นเป็น `DRY-RUN` เสมอ.
