from flask_wtf import FlaskForm
from wtforms import IntegerField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class RequestForm(FlaskForm):
    quantity = IntegerField('Talep Miktarı', validators=[
        DataRequired(message='Lütfen talep miktarını girin.'),
        NumberRange(min=1, message='Talep miktarı en az 1 olmalıdır.')
    ])
    request_note = TextAreaField('Talep Notu')
    submit = SubmitField('Talep Oluştur')

class ActionForm(FlaskForm):
    # Base form for simple actions like Cancel, Approve, Deliver
    submit = SubmitField('Gönder')

class RejectionForm(FlaskForm):
    manager_note = TextAreaField('Red Gerekçesi / Notu', validators=[
        DataRequired(message='Red gerekçesi yazılması zorunludur.')
    ])
    submit = SubmitField('Talebi Reddet')
