import ipaddress
from django.conf import settings
from django.shortcuts import redirect
def client_ip(request):
    remote=request.META.get('REMOTE_ADDR','127.0.0.1')
    if not settings.DEBUG and remote in ('127.0.0.1','::1'):
        try: return str(ipaddress.ip_address(request.META.get('HTTP_X_REAL_IP',remote)))
        except ValueError: pass
    return remote
class SecurityHeadersMiddleware:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        response=self.get_response(request)
        admin=request.path.startswith('/administracion/')
        response['Content-Security-Policy']="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'"+(" 'unsafe-inline'" if admin else '')+"; object-src 'none'; frame-ancestors 'none'; form-action 'self'; base-uri 'self'; connect-src 'self'"
        response['Permissions-Policy']='camera=(), microphone=(), geolocation=(), payment=()'
        if request.path.startswith(('/cuenta/','/pedidos/','/checkout/','/gestion/','/administracion/')): response['Cache-Control']='no-store, private'
        return response
class AdminOTPGuardMiddleware:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        if request.user.is_authenticated and request.user.is_staff and request.path.startswith(('/administracion/','/gestion/')):
            if request.session.get('staff_otp_user')!=str(request.user.pk): return redirect('staff_otp')
        return self.get_response(request)
