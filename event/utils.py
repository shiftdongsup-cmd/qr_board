import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
from django.conf import settings

def update_sheet(data_list):
    # 권한 설정
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    
    # 파일 경로를 절대 경로로 잡아주면 배포했을 때 에러가 안 납니다.
    key_path = os.path.join(settings.BASE_DIR, 'google_key.json')
    
    creds = ServiceAccountCredentials.from_json_keyfile_name(key_path, scope)
    client = gspread.authorize(creds)

    # 시트 열기 (구글 시트 제목을 정확히 적으세요)
    sheet = client.open("test1").sheet1

    # 데이터 추가
    sheet.append_row(data_list)
