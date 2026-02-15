import os
import pickle
from array import array
from datetime import datetime
import numpy as np
import cv2
import face_recognition
import cvzone
from firebase_admin import db
from firebase_admin import storage
from firebase_admin import credentials
import firebase_admin
from firebase_admin.storage import bucket

#здесь он выдаёт ошибку
# cred = credentials.Certificate("faceattendancerealtime-b4c2f-firebase-adminsdk-fbsvc-1f006dd263.json")
# firebase_admin.initialize_app(cred , {
#     "databaseURL":"https://faceattendancerealtime-b4c2f-default-rtdb.firebaseio.com/"
# })


from EncodeGenerator import encodeListKnownWithIds

cap = cv2.VideoCapture('http://192.168.100.13:8080/video')
cap.set(3,640)
cap.set(4,480)

imgBackground = cv2.imread('Resources/background.png')

folderModePath = "Resources/Modes"
modePathlist = os.listdir(folderModePath)
imgModeList = []
for path in modePathlist:
    imgModeList.append(cv2.imread(os.path.join(folderModePath , path)))


file = open('EncodeFile.p','rb')
encodeListKnownWithIds = pickle.load(file)
file.close()
encodeListKnown,studentIds = encodeListKnownWithIds

modeType = 0
counter = 0
id = -1
imgStudent = []

while True:
    success ,img = cap.read()

    imgS = cv2.resize(img,(0,0),None,0.25,0.25)
    imgS = cv2.cvtColor(imgS , cv2.COLOR_BGR2RGB)

    faceCurFrame = face_recognition.face_locations(imgS)
    encodeCurFrame = face_recognition.face_encodings(imgS,faceCurFrame)

    imgBackground[162:162+480,55:55+640] = img
    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

    if faceCurFrame:
        for encodeFace , faceLoc in zip(encodeCurFrame,faceCurFrame):
            matches = face_recognition.compare_faces(encodeListKnown,encodeFace)
            faceDis = face_recognition.face_distance(encodeListKnown,encodeFace)

            matchIndex = np.argmin(faceDis)

            if matches[matchIndex]:
                print('Known Face Detected')

                #прямоугольник по желанию
                y1,x2,y2,x1 = faceLoc
                y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
                bbox = 55+x1 , 162+y1 , x2-x1 , y2-y1
                imgBackground = cvzone.cornerRect(imgBackground,bbox,rt=0)
                id = studentIds[matchIndex]
                if counter == 0:
                    cvzone.putTextRect(imgBackground,'Loading',(275 , 400))
                    cv2.imshow('Face Attendance', imgBackground)
                    cv2.waitKey(1)
                    counter = 1
                    modeType = 1


        if counter!= 0:


            if counter == 1:
                studentInfo = db.reference(f'Students/{id}').get()
                print(studentInfo)

                image_path = f'Images/{id}.png'

                if os.path.exists(image_path):
                    imgStudent = cv2.imread(image_path)
                else:
                    imgStudent = cv2.imread('Resources/default.png')


                datetimeObject =  datetime.strptime(studentInfo['last_attendance_time'],
                                                    '%Y-%m-%d %H:%M:%S')
                secondElapsed = (datetime.now() - datetimeObject).total_seconds()
                print(secondElapsed)
                #ВРЕЕЕМЯ
                if secondElapsed>30:
                    ref = db.reference(f'Students/{id}')
                    studentInfo['total_attendance'] +=1
                    ref.child('total_attendance').set(studentInfo['total_attendance'])
                    ref.child('last_attendance_time').set(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                else:
                    modeType = 3
                    counter = 0
                    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

            if modeType != 3:

                if 10<counter<20:
                    modeType = 2

                imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

                if counter <= 10:
                    cv2.putText(imgBackground, str(studentInfo['total_attendance']), (861, 125),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1)

                    cv2.putText(imgBackground, str(studentInfo['major']), (1006, 550),
                                cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)

                    cv2.putText(imgBackground, str(id), (1006, 493),
                                cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)

                    cv2.putText(imgBackground, str(studentInfo['where']), (910, 625),
                                cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1)

                    cv2.putText(imgBackground, str(studentInfo['year']), (1025, 625),
                                cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1)

                    cv2.putText(imgBackground, str(studentInfo['starting_year']), (1125, 625),
                                cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1)

                    (w , h), _ = cv2.getTextSize(studentInfo['name'], cv2.FONT_HERSHEY_COMPLEX, 1 , 1)
                    offset = (414-w)//2
                    cv2.putText(imgBackground, str(studentInfo['name']), (808+offset, 445),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1)

                    imgBackground[175:175+216,909:909+216] = imgStudent

                counter += 1

                if counter>=20:
                    counter = 0
                    modeType = 0
                    studentInfo = []
                    imgStudent = []
                    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]
    else:
        modeType = 0
        counter = 0

    # cv2.imshow('Webcam' , img)
    cv2.imshow('Face Attendance' , imgBackground)
    cv2.waitKey(1)