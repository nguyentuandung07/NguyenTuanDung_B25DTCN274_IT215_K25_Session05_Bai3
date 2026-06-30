from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

# --- 1. DỮ LIỆU GIẢ LẬP (MOCK DATA) ---
students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

# --- 2. MODEL VALIDATION ---
class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int

# --- 3. API ENDPOINT ---
@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(reg: RegistrationCreate):
    # Bước 1: Kiểm tra student_id có tồn tại không
    student = next((s for s in students if s["id"] == reg.student_id), None)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Student not found"
        )

    # Bước 2: Kiểm tra course_id có tồn tại không
    course = next((c for c in courses if c["id"] == reg.course_id), None)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Course not found"
        )

    # Bước 3: Xử lý Bẫy 1 - Kiểm tra đăng ký trùng
    is_duplicate = any(
        r["student_id"] == reg.student_id and r["course_id"] == reg.course_id 
        for r in registrations
    )
    if is_duplicate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Student already registered this course"
        )

    # Bước 4: Xử lý Bẫy 2 - Kiểm tra sĩ số khóa học
    current_enrolled = sum(1 for r in registrations if r["course_id"] == reg.course_id)
    if current_enrolled >= course["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Course is full"
        )

    # Bước 5: Tạo bản ghi mới (Auto-increment ID đơn giản)
    new_id = max((r["id"] for r in registrations), default=0) + 1
    new_registration = {
        "id": new_id,
        "student_id": reg.student_id,
        "course_id": reg.course_id
    }
    
    # Lưu vào database (ở đây là list memory)
    registrations.append(new_registration)

    # Trả về kết quả
    return new_registration