from .models import CafeSettings


def cafe(request):
    return {"cafe": CafeSettings.load()}
