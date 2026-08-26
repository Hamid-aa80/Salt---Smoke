import json
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import FileResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import MenuItem, NewsletterSignup, Reservation

BASE_DIR = Path(__file__).resolve().parent.parent


def frontend_file(request, filename):
    return FileResponse((BASE_DIR / filename).open("rb"))


def api_docs(request):
    return FileResponse((BASE_DIR / "API-DOCUMENTATION.md").open("rb"), content_type="text/markdown")


def health(request):
    return JsonResponse({"status": "API is running"})


def _json_body(request):
    try:
        return json.loads(request.body or "{}")
    except json.JSONDecodeError:
        raise ValueError("Request body must be valid JSON")


def _json_error(message, status=400):
    return JsonResponse({"success": False, "errors": [message]}, status=status)


def _model_data(obj):
    data = {
        field.name: getattr(obj, field.name)
        for field in obj._meta.fields
    }
    for key, value in data.items():
        if hasattr(value, "isoformat"):
            data[key] = value.isoformat()
    return data


@csrf_exempt
@require_http_methods(["GET", "POST"])
def reservations(request):
    if request.method == "GET":
        return JsonResponse({"success": True, "data": [_model_data(item) for item in Reservation.objects.all()]})

    try:
        payload = _json_body(request)
    except ValueError as error:
        return _json_error(str(error))
    reservation = Reservation(
        name=str(payload.get("name", "")).strip(),
        email=payload.get("email", ""),
        date=payload.get("date", ""),
        time=payload.get("time", ""),
        guests=payload.get("guests", 0),
        requests=payload.get("requests", ""),
    )
    errors = []
    if len(reservation.name) < 2:
        errors.append("Name must be at least 2 characters")
    try:
        reservation.full_clean()
    except ValidationError as error:
        errors.extend(sum(error.message_dict.values(), []))
    if errors:
        return JsonResponse({"success": False, "errors": errors}, status=400)
    reservation.save()
    return JsonResponse(
        {"success": True, "message": "Reservation created successfully", "reservationId": reservation.id},
        status=201,
    )


@require_http_methods(["GET"])
def reservation_detail(request, reservation_id):
    try:
        reservation = Reservation.objects.get(pk=reservation_id)
    except Reservation.DoesNotExist:
        return _json_error("Reservation not found", 404)
    return JsonResponse({"success": True, "data": _model_data(reservation)})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def newsletter_signup(request):
    if request.method == "GET":
        return JsonResponse({"success": True, "data": [_model_data(item) for item in NewsletterSignup.objects.all()]})
    try:
        payload = _json_body(request)
        email = payload.get("email", "")
        validate_email(email)
        signup, created = NewsletterSignup.objects.get_or_create(email=email)
    except (ValueError, ValidationError):
        return _json_error("Invalid email format")
    if not created:
        return _json_error("Email already subscribed", 409)
    return JsonResponse({"success": True, "message": "Successfully subscribed", "signupId": signup.id}, status=201)


def newsletter_signups(request):
    return JsonResponse({"success": True, "data": [_model_data(item) for item in NewsletterSignup.objects.all()]})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def menu_items(request):
    if request.method == "GET":
        items = MenuItem.objects.all()
        category = request.GET.get("category")
        if category:
            items = items.filter(category=category)
        return JsonResponse({"success": True, "data": [_model_data(item) for item in items]})
    try:
        payload = _json_body(request)
        item = MenuItem.objects.create(**payload)
    except (ValueError, TypeError, ValidationError) as error:
        return _json_error(str(error))
    return JsonResponse({"success": True, "message": "Menu item created successfully", "data": _model_data(item)}, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def menu_item_detail(request, item_id):
    try:
        item = MenuItem.objects.get(pk=item_id)
    except MenuItem.DoesNotExist:
        return _json_error("Menu item not found", 404)
    if request.method == "GET":
        return JsonResponse({"success": True, "data": _model_data(item)})
    if request.method == "DELETE":
        item.delete()
        return JsonResponse({"success": True, "message": "Menu item deleted successfully"})
    try:
        payload = _json_body(request)
        for field in ("name", "category", "description", "price", "image", "is_chefs_pick"):
            if field in payload:
                setattr(item, field, payload[field])
        item.full_clean()
        item.save()
    except (ValueError, TypeError, ValidationError) as error:
        return _json_error(str(error))
    return JsonResponse({"success": True, "message": "Menu item updated successfully", "data": _model_data(item)})
