from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired

class EditUserRoleForm(FlaskForm):
    role = SelectField('Rol', choices=[
        ('user', 'Normal Kullanıcı'),
        ('inventory_manager', 'Envanter Sorumlusu'),
        ('admin', 'Yönetici (Admin)')
    ], validators=[DataRequired(message='Lütfen bir rol seçin.')])
    submit = SubmitField('Rolü Güncelle')
