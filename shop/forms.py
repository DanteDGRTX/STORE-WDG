from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, SetPasswordForm
from django.contrib.auth import password_validation
from .models import User,Address,ContactMessage,Incident,Review,Order

class RegisterForm(UserCreationForm):
    email=forms.EmailField(label='Correo electronico',max_length=254)
    first_name=forms.CharField(label='Nombre',max_length=100)
    last_name=forms.CharField(label='Apellidos',max_length=100)
    accept=forms.BooleanField(label='Acepto los terminos y la politica de privacidad de la demostracion')
    class Meta: model=User; fields=['first_name','last_name','email','password1','password2']
    def clean_email(self):
        email=self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError('Ya existe una cuenta con este correo.')
        return email
class LoginForm(AuthenticationForm):
    username=forms.EmailField(label='Correo electronico',widget=forms.EmailInput(attrs={'autocomplete':'username'}))
    password=forms.CharField(label='Contrasena',strip=False,widget=forms.PasswordInput(attrs={'autocomplete':'current-password'}))
    def clean_username(self): return self.cleaned_data['username'].strip().lower()
class AddressForm(forms.ModelForm):
    class Meta:
        model=Address; exclude=['user']
        labels={'recipient':'Nombre de quien recibe','phone':'Telefono','department':'Departamento','city':'Provincia','district':'Distrito','street':'Direccion','reference':'Referencia (opcional)'}
    def clean_phone(self):
        value=self.cleaned_data['phone'].replace(' ','').replace('-','')
        import re
        if not re.fullmatch(r'(?:\+51)?9\d{8}',value): raise forms.ValidationError('Ingresa un celular peruano de9digitos, con +51opcional.')
        return value
class CheckoutForm(AddressForm):
    plan=forms.ChoiceField(label='Modalidad de pago',choices=Order.PLANS,widget=forms.RadioSelect,initial='full')
    nonce=forms.UUIDField(widget=forms.HiddenInput)
    accept=forms.BooleanField(label='Entiendo que el pedido, el pago y el envio son simulados')
class ContactForm(forms.ModelForm):
    class Meta:
        model=ContactMessage; fields=['name','email','message']
        labels={'name':'Nombre','email':'Correo electronico','message':'Mensaje'}
        widgets={'message':forms.Textarea(attrs={'rows':5})}
class IncidentForm(forms.ModelForm):
    class Meta:
        model=Incident; fields=['subject','message']; labels={'subject':'Asunto','message':'Cuentanos que ocurrio'}
class ReviewForm(forms.ModelForm):
    class Meta:
        model=Review; fields=['rating','comment']; labels={'rating':'Puntuacion (1 a5)','comment':'Tu opinion'}
class RecoverForm(forms.Form):
    email=forms.EmailField(label='Correo de tu cuenta')
    code=forms.CharField(label='Codigo de recuperacion',max_length=100,widget=forms.PasswordInput)
    password1=forms.CharField(label='Nueva contrasena',widget=forms.PasswordInput)
    password2=forms.CharField(label='Repite la nueva contrasena',widget=forms.PasswordInput)
    def clean(self):
        data=super().clean()
        if data.get('password1')!=data.get('password2'): self.add_error('password2','Las contrasenas no coinciden.')
        if data.get('password1'):
            try: password_validation.validate_password(data['password1'])
            except forms.ValidationError as e: self.add_error('password1',e)
        return data
class StaffOrderForm(forms.Form):
    status=forms.ChoiceField(label='Nuevo estado',choices=Order.STATUS)
    message=forms.CharField(label='Mensaje para el cliente',max_length=500,required=False,widget=forms.Textarea(attrs={'rows':2}))
    supplier_reference=forms.CharField(label='Referencia de compra al proveedor',max_length=120,required=False)
    supplier_cost_paid=forms.DecimalField(label='Costo pagado al proveedor (simulado)',min_value=0,max_digits=12,decimal_places=2,required=False)
    carrier=forms.CharField(label='Transportista (simulado)',max_length=80,required=False)
    tracking_code=forms.CharField(label='Codigo de seguimiento',max_length=100,required=False)
    tracking_url=forms.URLField(label='Enlace de seguimiento (opcional)',required=False)
    verified_supplier=forms.BooleanField(label='Confirme referencia, precio, talla y disponibilidad del proveedor',required=False)
