from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('Kullanıcı Adı', validators=[DataRequired(message='Kullanıcı adı gereklidir.')])
    password = PasswordField('Şifre', validators=[DataRequired(message='Şifre gereklidir.')])
    remember_me = BooleanField('Beni Hatırla')
    submit = SubmitField('Giriş Yap')

class RegistrationForm(FlaskForm):
    username = StringField('Kullanıcı Adı', validators=[
        DataRequired(message='Kullanıcı adı gereklidir.'),
        Length(min=3, max=50, message='Kullanıcı adı 3 ile 50 karakter arasında olmalıdır.')
    ])
    email = StringField('E-posta', validators=[
        DataRequired(message='E-posta gereklidir.'),
        Email(message='Geçersiz e-posta adresi.')
    ])
    password = PasswordField('Şifre', validators=[
        DataRequired(message='Şifre gereklidir.'),
        Length(min=6, message='Şifre en az 6 karakter olmalıdır.')
    ])
    confirm_password = PasswordField('Şifre (Tekrar)', validators=[
        DataRequired(message='Şifre onayı gereklidir.'),
        EqualTo('password', message='Şifreler eşleşmiyor.')
    ])
    department_id = SelectField('Departman', coerce=int, validators=[DataRequired(message='Departman seçimi gereklidir.')])
    submit = SubmitField('Kayıt Ol')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Bu kullanıcı adı zaten alınmış.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Bu e-posta adresi zaten kayıtlı.')
