from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel

app = FastAPI()


class CourseRequest(BaseModel):
    code: str
    name: str
    duration: int
    fee: int


courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


def validate_course(course_request: CourseRequest, current_id=None):
    if course_request.name.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="name khong duoc rong"
        )

    if course_request.duration <= 0:
        raise HTTPException(
            status_code=400,
            detail="duration phai lon hon 0"
        )

    if course_request.fee < 0:
        raise HTTPException(
            status_code=400,
            detail="fee phai lon hon hoac bang 0"
        )

    for course in courses:
        if (
            course["code"].lower() == course_request.code.lower()
            and course["id"] != current_id
        ):
            raise HTTPException(
                status_code=400,
                detail="code da ton tai"
            )


@app.get("/courses", tags=["Courses"])
def get_courses(
    keyword: str = None,
    min_fee: int = Query(None),
    max_fee: int = Query(None)
):
    result = courses

    if keyword:
        result = [
            course for course in result
            if keyword.lower() in course["name"].lower()
            or keyword.lower() in course["code"].lower()
        ]

    if min_fee is not None:
        result = [
            course for course in result
            if course["fee"] >= min_fee
        ]

    if max_fee is not None:
        result = [
            course for course in result
            if course["fee"] <= max_fee
        ]

    return {
        "status": "Success",
        "message": "Lay danh sach thanh cong",
        "data": result
    }


@app.get("/courses/{course_id}", tags=["Courses"])
def get_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return {
                "status": "Success",
                "message": "Lay chi tiet thanh cong",
                "data": course
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )


@app.post("/courses", tags=["Courses"], status_code=status.HTTP_201_CREATED)
def create_course(course_request: CourseRequest):
    validate_course(course_request)

    new_course = {
        "id": len(courses) + 1,
        "code": course_request.code,
        "name": course_request.name,
        "duration": course_request.duration,
        "fee": course_request.fee
    }

    courses.append(new_course)

    return {
        "status": "Success",
        "message": "Them thanh cong",
        "data": new_course
    }


@app.put("/courses/{course_id}", tags=["Courses"])
def update_course(course_id: int, course_request: CourseRequest):
    validate_course(course_request, course_id)

    for course in courses:
        if course["id"] == course_id:
            course["code"] = course_request.code
            course["name"] = course_request.name
            course["duration"] = course_request.duration
            course["fee"] = course_request.fee

            return {
                "status": "Success",
                "message": "Cap nhat thanh cong",
                "data": course
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )


@app.delete("/courses/{course_id}", tags=["Courses"])
def delete_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            courses.remove(course)

            return {
                "status": "Success",
                "message": "Xoa thanh cong"
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )