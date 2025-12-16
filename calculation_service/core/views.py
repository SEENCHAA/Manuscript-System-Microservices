import json
import time
import threading
import requests
from django.http import JsonResponse # type: ignore
from django.views.decorators.csrf import csrf_exempt # type: ignore

GO_CALLBACK_URL = "http://127.0.0.1:8081/api/internal/result"
SECRET_TOKEN = "secret_lab8_token"

def background_calculation(manuscript_id, letters):
    print(f"[{manuscript_id}] Start calculation...")
    time.sleep(10) 

    weighted_sum_start = 0
    weighted_sum_end = 0
    total_qty = 0

    for l in letters:
        qty = l.get('quantity', 0) or l.get('Quantity', 1)
        letter_info = l.get('letter', {}) or l.get('Letter', {}) or l
        
        p_start = letter_info.get('period_start', 1000) or letter_info.get('PeriodStart', 1000)
        p_end = letter_info.get('period_end', 1100) or letter_info.get('PeriodEnd', 1100)

        weighted_sum_start += p_start * qty
        weighted_sum_end += p_end * qty
        total_qty += qty

    result_text = "Не удалось определить"
    if total_qty > 0:
        avg_start = int(weighted_sum_start / total_qty)
        avg_end = int(weighted_sum_end / total_qty)
        result_text = f"{avg_start} – {avg_end} гг."
    else:
        result_text = "Данных недостаточно"

    payload = {
        "manuscript_id": manuscript_id,
        "calculated_period": result_text,
        "status": "finished"
    }
    
    headers = {
        "Authorization": SECRET_TOKEN,
        "Content-Type": "application/json"
    }

    try:
        requests.put(GO_CALLBACK_URL, json=payload, headers=headers)
        print(f"[{manuscript_id}] Result sent to Go")
    except Exception as e:
        print(f"[{manuscript_id}] Error sending callback: {e}")

@csrf_exempt
def calculate_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            manuscript_id = data.get('id')
            letters = data.get('letters', [])

            t = threading.Thread(target=background_calculation, args=(manuscript_id, letters))
            t.start()

            return JsonResponse({"status": "accepted", "message": "Calculation started"})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
            
    return JsonResponse({"error": "Method not allowed"}, status=405)