import firebase_admin
from firebase_admin import credentials
from firebase_admin import db

cred = credentials.Certificate("faceattendancerealtime-b4c2f-firebase-adminsdk-fbsvc-1f006dd263.json")
firebase_admin.initialize_app(cred , {
    "databaseURL":"https://faceattendancerealtime-b4c2f-default-rtdb.firebaseio.com/"
})


ref = db.reference('Students')

data = {
    "321655":
        {
            'name':'Тимур',
            'major':'Ученик',
            'starting_year':2025,
            'total_attendance':0,
            'where': 'Здесь',
            'year':16,
            'last_attendance_time':'2022-12-11 00:54:34'
        },
    "852741":
        {
            'name':'Роналдо',
            'major':'Легенда',
            'starting_year':2025,
            'total_attendance':0,
            'where': 'Here',
            'year':40,
            'last_attendance_time':'2022-12-11 00:54:34'
        },
    "963852":
        {
            'name':'Илон',
            'major':'Физика',
            'starting_year':2025,
            'total_attendance':0,
            'where': 'Here',
            'year':54,
            'last_attendance_time':'2022-12-11 00:54:34'
        },
}

for key,value in data.items():
    ref.child(key).set(value)