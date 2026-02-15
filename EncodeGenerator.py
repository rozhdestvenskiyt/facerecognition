import cv2
import face_recognition
import pickle
import os
from firebase_admin import db
from firebase_admin import storage
from firebase_admin import credentials
import firebase_admin


cred = credentials.Certificate("faceattendancerealtime-b4c2f-firebase-adminsdk-fbsvc-1f006dd263.json")
firebase_admin.initialize_app(cred , {
    "databaseURL":"https://faceattendancerealtime-b4c2f-default-rtdb.firebaseio.com/",
    # 'storageBucket':"сслыка из firebase"
})


folderPath = "Images"
Pathlist = os.listdir(folderPath)
imgList = []
studentIds = []
for path in Pathlist:
    imgList.append(cv2.imread(os.path.join(folderPath , path)))
    studentIds.append(os.path.splitext(path)[0])


    # для storage google
    # fileName = f'{folderPath}/{path}'
    # bucket = storage.bucket()
    # blob = bucket.blob(fileName)
    # blob.upload_from_filename(fileName)


def findEncodings(ImagesList):
    encodeList = []
    for img in ImagesList:
        img = cv2.cvtColor(img , cv2.COLOR_BGR2RGB)
        encode = face_recognition.face_encodings(img)[0]
        encodeList.append(encode)

    return encodeList

encodeListKnown = findEncodings(imgList)
encodeListKnownWithIds = [encodeListKnown,studentIds]

file = open('EncodeFile.p','wb')
pickle.dump(encodeListKnownWithIds,file)
file.close()