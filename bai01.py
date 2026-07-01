from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class NewCourse(BaseModel):
    code : str 
    name : str = Field(..., min_length=1)
    duration : int = Field(gt=0)
    fee : int = Field(ge=0)

@app.post("/courses", status_code=201)
def add_course(new_course : NewCourse):
    for c in courses:
        if c["code"] == new_course.code:
            raise HTTPException(
                status_code=409,
                detail='Code đã tồn tại!'
            )
    course = {
        "id": len(courses) + 1,
        "code": new_course.code,
        "name": new_course.name,
        "duration": new_course.duration,
        "fee": new_course.fee
    }

    courses.append(course)
    return {
        "message": "Thêm khóa học thành công",
        "data": course
    }

@app.get("/courses")
def list_course(
    keyword : Optional[str] = Query(None, description='Tìm theo name hoặc code'),
    min_fee : Optional[int] = Query(None, description='lọc khóa học có học phí từ mức này trở lên'),
    max_fee : Optional[int] = Query(None, description="lọc khóa học có học phí nhỏ hơn hoặc bằng mức này")
):
    result = courses

    if keyword:
        result = [c for c in result if c['code'].lower() == keyword.lower() or keyword.lower() in c['name'].lower()]
    
    if min_fee is not None and min_fee >= 0:
        result = [c for c in result if c['fee'] >= min_fee]

    if max_fee is not None and max_fee >= 0:
        result = [c for c in result if c['fee'] <= max_fee]

    return result

@app.get("/courses/{course_id}")
def find_course(course_id : int):
    for c in courses:
        if c['id'] == course_id:
            return {
                "message": "Đã tìm thấy khóa học",
                "data" : c
            }
        
    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )

@app.put("/courses/{course_id}")
def update_course(course_id : int, update_course : NewCourse):
    for c in courses:
        if c['id'] == course_id:
            c.update(update_course.model_dump())
            return {
                "message": "Cập nhật thành công",
                "data" : c
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )
        
@app.delete("/courses/{course_id}")
def delete_course(course_id : int):
    for c in courses:
        if c['id'] == course_id:
            courses.remove(c)
            return {
                "message": "Đã xóa thành công",
                "data": courses
            }
        
    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )