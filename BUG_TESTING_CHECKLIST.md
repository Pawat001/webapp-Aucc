# 🧪 Bug Testing Checklist - ทดสอบทุกฟังก์ชันในระบบ

## ✅ เคสการทดสอบที่ต้องทำ

### 1. **K-Neighbors Parameter Testing**
- [ ] **Test K=3**: วิเคราะห์ไฟล์ 2-3 ไฟล์ ดูว่า Network Graph แสดง 3 edges ต่อไฟล์
- [ ] **Test K=10**: วิเคราะห์ไฟล์เดิม ดูว่า edges เพิ่มขึ้นเป็น 10
- [ ] **Test K=30**: วิเคราะห์ไฟล์เดิม ดูว่า edges เพิ่มขึ้นเป็น 30
- [ ] **Verify Pagination**: กดขยายดู "Analysis by Input" ว่าแสดง Top K ตามที่ตั้ง
- [ ] **Check Response**: ดู Parameters ในผลลัพธ์ว่าแสดงค่า K ที่ส่งไปจริง

### 2. **RuntimeError Testing** (matplotlib/tkinter)
- [ ] **Test Single Analysis**: วิเคราะห์ครั้งแรก ไม่ควรเกิด error
- [ ] **Test Multiple Analyses**: กดวิเคราะห์ 5 ครั้งติดกัน (ไม่ต้อง refresh หน้า) ต้องไม่เกิด RuntimeError
- [ ] **Test Different Files**: เปลี่ยนไฟล์ทุกครั้งที่วิเคราะห์ ต้องไม่เกิด error
- [ ] **Check Console**: ดู backend terminal ต้องไม่มี "main thread is not in main loop"

### 3. **Interactive Network Filters**
#### 3.1 **Threshold Slider**
- [ ] เลื่อน threshold 0% → 100% ต้องเห็น edges ลดน้อยลง
- [ ] เลื่อนแบบ smooth ต้องไม่กระตุก (debounce 150ms)
- [ ] กราฟต้อง auto-fit หลังเลื่อน slider (animation 1 วินาที)

#### 3.2 **Best Match Only**
- [ ] กดเปิด → แสดงเฉพาะ edge ที่คล้ายที่สุด 1 เส้นต่อ input
- [ ] กดปิด → กลับมาแสดง edges ทั้งหมด
- [ ] ต้อง auto-fit หลังเปลี่ยน

#### 3.3 **Genre Filter**
- [ ] เลือก 1 genre → แสดงเฉพาะ nodes ของ genre นั้น
- [ ] เลือก multiple genres → แสดง nodes ของทุก genre ที่เลือก
- [ ] ยกเลิกทั้งหมด → แสดงครบ
- [ ] ต้อง auto-fit หลังเปลี่ยน

#### 3.4 **Search Function**
- [ ] พิมพ์ชื่อไฟล์ → highlight node สีเหลือง, nodes อื่นจาง
- [ ] ลบคำค้นหา → กลับมาปกติ
- [ ] ต้อง auto-fit ไปที่ node ที่เจอ

#### 3.5 **Reset Filters**
- [ ] กด Reset → ทุก filter กลับค่าเริ่มต้น (threshold=0, best match=off, all genres, no search)
- [ ] กราฟแสดงครบทุกอัน

#### 3.6 **Fit View Button**
- [ ] กดแล้วกราฟซูมให้เห็นทุก node พอดี

### 4. **File Upload Testing**
#### 4.1 **Input Files**
- [ ] อัพโหลด 1 ไฟล์ → วิเคราะห์ได้
- [ ] อัพโหลด 5 ไฟล์ → วิเคราะห์ได้
- [ ] อัพโหลด 60 ไฟล์ (max) → วิเคราะห์ได้
- [ ] อัพโหลด 61 ไฟล์ → ต้องแจ้งเตือนว่าเกิน limit
- [ ] อัพโหลด .txt, .docx, .pdf → รองรับทั้งหมด
- [ ] อัพโหลดไฟล์ชื่อภาษาไทย → อ่านได้

#### 4.2 **Database Files**
- [ ] อัพโหลด .zip database → แตกและโหลดได้
- [ ] โครงสร้าง folder: database/genre/ → อ่าน genre ถูกต้อง
- [ ] ไม่จำกัดจำนวนไฟล์ใน database

#### 4.3 **Folder Upload**
- [ ] กด "Choose Folder" → เปิด folder picker (ไม่ใช่ file picker)
- [ ] เลือก folder → อัพโหลดไฟล์ทั้งหมดใน folder
- [ ] Subfolder → อัพโหลด recursive

### 5. **Visualization Testing**
#### 5.1 **Heatmap**
- [ ] แสดงได้ (PNG image)
- [ ] จำกัด 30×30 ตาม similarity rank
- [ ] สี gradient ชัดเจน
- [ ] กดขยายใหญ่ใน modal → เลื่อนดูได้

#### 5.2 **Static Network PNG**
- [ ] แสดงได้
- [ ] จำนวน edges ตรงกับ K parameter
- [ ] กดขยายใหญ่ใน modal → เลื่อนดูได้

#### 5.3 **Interactive Network**
- [ ] แสดง Vis.js network สำเร็จ
- [ ] คลิก node → highlight
- [ ] ลากกราฟได้
- [ ] ซูม in/out ได้ (mouse wheel)
- [ ] ไม่มี console error

### 6. **Report Display**
- [ ] แสดงเป็นตาราง HTML (ไม่ใช่ text ธรรมดา)
- [ ] มี badges สีตามสถานะ (✅ Duplicate, ⚠️ Similar, ✔️ Pass)
- [ ] มี progress bar แสดง similarity score
- [ ] ข้อมูลครบถ้วน: Input → Matched Database File, Score, Genre

### 7. **Edge Cases**
- [ ] **No Input**: ไม่อัพโหลดไฟล์ → แจ้งเตือน
- [ ] **No Database**: ไม่อัพโหลด database → แจ้งเตือน
- [ ] **Empty File**: อัพโหลดไฟล์ว่าง → ต้องจัดการได้
- [ ] **Large File**: อัพโหลดไฟล์ใหญ่ (>10MB) → ต้องประมวลผลได้
- [ ] **Special Characters**: ชื่อไฟล์มีอักขระพิเศษ → ต้องอ่านได้
- [ ] **Mixed Languages**: ไฟล์ผสมภาษาไทย-อังกฤษ → วิเคราะห์ได้

### 8. **Performance Testing**
- [ ] วิเคราะห์ 60 input × 100 database → เสร็จภายใน 2 นาที
- [ ] ไม่มี memory leak (กด F12 → Performance monitor)
- [ ] Backend ไม่ crash หลังวิเคราะห์หลายครั้ง

### 9. **UI/UX Testing**
- [ ] Loading indicator แสดงตอนประมวลผล
- [ ] Pagination แสดง "Show Top 10" แล้วมีปุ่ม "Expand"
- [ ] Error message ชัดเจน
- [ ] Responsive design (ลองปรับขนาดหน้าต่าง)

---

## 🐛 Bugs พบแล้ว

| # | Bug | สถานะ | แก้ไขแล้ว |
|---|-----|-------|-----------|
| 1 | RuntimeError: tkinter "main thread is not in main loop" | ✅ Fixed | ใช้ `matplotlib.use('Agg')` |
| 2 | Network graph ไม่ auto-fit หลัง filter | ✅ Fixed | เพิ่ม `autoFitToVisible()` |
| 3 | Threshold slider กระตุก | ✅ Fixed | เพิ่ม debounce 150ms |
| 4 | Folder picker แสดงเป็น file picker | ✅ Fixed (ถ้าแก้แล้ว) | เพิ่ม `directory` attribute |

---

## 📝 วิธีทดสอบ

### ขั้นตอนที่ 1: Start System
```bash
cd c:\Users\s3795\OneDrive\เดสก์ท็อป\webapp
start-all-windows.bat
```

### ขั้นตอนที่ 2: เปิด Browser
```
http://localhost:5174
```

### ขั้นตอนที่ 3: ทดสอบตามรายการ
- ✅ Check แต่ละรายการเมื่อผ่าน
- ❌ บันทึก bug ที่เจอ
- 📝 เขียนรายละเอียดใน section "Bugs พบแล้ว"

---

## 🚀 Quick Test Script

สร้างไฟล์ test ง่ายๆ:
```bash
# สร้างไฟล์ทดสอบ
echo "This is a test story about adventure." > test_folder/test1.txt
echo "Another adventure story with dragons." > test_folder/test2.txt
echo "A romantic tale of love." > test_folder/test3.txt
```

จากนั้นทดสอบ:
1. อัพโหลด test_folder/
2. อัพโหลด database จาก sample_data/database/
3. ตั้ง K=5
4. กดวิเคราะห์
5. ทดสอบทุก filter ใน Interactive Network
6. กดวิเคราะห์อีก 3 ครั้ง (เช็ค RuntimeError)
