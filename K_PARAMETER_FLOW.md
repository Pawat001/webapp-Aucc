# 🎯 K Parameter Flow - จุดที่ค่า K มีผลต่อการแสดงผล

## การไหลของค่า K-Neighbors

### 1. **Frontend Input** (ผู้ใช้ป้อนค่า)
- ที่: `frontend/src/index.tsx` line 153-159
- Input Element: `<input id="kNeighbors" type="number" value="10" min="1" max="60">`
- ค่าเริ่มต้น: **10**
- ค่าสูงสุด: **60**

### 2. **ส่งไปยัง Backend** 
- ที่: `frontend/public/static/app.js` line 416
```javascript
formData.append('k_neighbors', document.getElementById('kNeighbors').value);
```

### 3. **Backend API รับค่า**
- ที่: `backend/main.py` line 156
```python
k_neighbors: int = Form(3, description="Number of nearest neighbors to return")
```
- ส่งต่อไป: line 307
```python
results = await asyncio.to_thread(
    run_pipeline,
    k_neighbors=k_neighbors,  # ← ค่าที่ผู้ใช้ส่งมา
    ...
)
```

### 4. **Pipeline ใช้งานค่า K** (จุดสำคัญ!)
ที่: `backend/novel_similarity_pipeline.py`

#### 4.1 **Network Graph - จำนวน Edge** (line 395)
```python
# ลิมิตจำนวน edges ตาม K
order = order[:k_neighbors]  # ← ถ้า K=10 จะเอาแค่ 10 edges ที่คล้ายที่สุด
```
**ผลลัพธ์**: กราฟแสดงเฉพาะ **K edges** ที่มีความคล้ายสูงสุดต่อแต่ละไฟล์

#### 4.2 **Static Network Image** (line 494)
```python
plot_network(
    G, 
    input_labels, 
    topk=k_neighbors,  # ← ใช้ K เป็น topk
    ...
)
```
**ผลลัพธ์**: รูปภาพกราฟแสดงเฉพาะ **K connections** ที่ดีที่สุด

#### 4.3 **Interactive Network JSON** (line 260-360)
```python
def generate_network_json(...):
    # สร้าง edges ทั้งหมด (ไม่จำกัดด้วย K)
    # แต่ frontend สามารถกรองด้วย threshold slider ได้
```
**หมายเหตุ**: Interactive network ได้รับ edges **ทั้งหมด** แต่แสดงผลตาม threshold filter บน UI

## 🎨 สรุปผลการแสดงผล

| ค่า K | Network Graph | Analysis by Input | Heatmap | Interactive Network |
|-------|---------------|-------------------|---------|---------------------|
| 3     | แสดง 3 edges ต่อไฟล์ | แสดง Top 3 | ไม่เปลี่ยน | ขึ้นกับ threshold slider |
| 10    | แสดง 10 edges ต่อไฟล์ | แสดง Top 10 | ไม่เปลี่ยน | ขึ้นกับ threshold slider |
| 30    | แสดง 30 edges ต่อไฟล์ | แสดง Top 30 | ไม่เปลี่ยน | ขึ้นกับ threshold slider |

## ✅ วิธีทดสอบว่า K ทำงาน

1. วิเคราะห์ด้วย K=3 → ดูกราฟจะมีเส้นเชื่อมน้อย
2. วิเคราะห์ด้วย K=10 → ดูกราฟจะมีเส้นเชื่อมเพิ่มขึ้น
3. วิเคราะห์ด้วย K=30 → ดูกราฟจะมีเส้นเชื่อมหนาแน่น
4. เปรียบเทียบ "Analysis by Input" ว่ามีรายการเพิ่มขึ้นตาม K

## 📊 ข้อสังเกต

- **Heatmap** ไม่ขึ้นกับ K (แสดงความคล้ายทั้งหมด, จำกัดแค่ 30×30 ตาม similarity rank)
- **Interactive Network** ไม่ขึ้นกับ K โดยตรง (กรองด้วย threshold slider แทน)
- **Static Network PNG** และ **Analysis by Input** ขึ้นกับ K โดยตรง
