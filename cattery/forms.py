import re
from django import forms
from PIL import Image
from .models import UserProfile, Cat


NL_PHONE_RE = re.compile(r"^(?:\+31|0)[1-9]\d{8}$")
NL_POSTCODE_RE = re.compile(r"^[1-9][0-9]{3}\s?[A-Z]{2}$")


class ProfielForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = [
            'voornaam', 'achternaam', 'telefoon', 'straat', 'huisnummer',
            'postcode', 'woonplaats', 'motivatie', 'foto'
        ]
        labels = {
            'voornaam': 'Voornaam',
            'achternaam': 'Achternaam',
            'telefoon': 'Telefoon',
            'straat': 'Straat',
            'huisnummer': 'Huisnummer',
            'postcode': 'Postcode',
            'woonplaats': 'Woonplaats',
            'motivatie': 'Motivatie',
            'foto': 'Profielfoto (jpg/png, max 2MB)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        base = 'w-full rounded-md border border-gray-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-amber-500'
        for name, field in self.fields.items():
            css = base
            if name == 'motivatie':
                field.widget.attrs.setdefault('rows', 5)
            if name == 'foto':
                # Style file input and accept images only
                field.widget.attrs.setdefault('accept', 'image/*')
                field.widget.attrs.setdefault('class', 'block w-full text-sm text-gray-700 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-amber-50 file:text-amber-700 hover:file:bg-amber-100')
                continue
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' ' + css).strip()

    def clean_telefoon(self):
        tel = (self.cleaned_data.get('telefoon') or '').replace(' ', '')
        if not NL_PHONE_RE.match(tel):
            raise forms.ValidationError('Voer een geldig Nederlands telefoonnummer in (bv. 0612345678 of +31612345678).')
        return tel

    def clean_postcode(self):
        pc = (self.cleaned_data.get('postcode') or '').upper().replace(' ', '')
        if not NL_POSTCODE_RE.match(pc):
            raise forms.ValidationError('Voer een geldige Nederlandse postcode in (1234 AB).')
        return pc[:4] + ' ' + pc[4:]

    def clean_foto(self):
        foto = self.cleaned_data.get('foto')
        if not foto:
            return foto
        if foto.size > 2 * 1024 * 1024:
            raise forms.ValidationError('Afbeelding is te groot (max 2MB).')
        # Check content type header first
        content_type = getattr(foto, 'content_type', '')
        if content_type not in {'image/jpeg', 'image/png'}:
            raise forms.ValidationError('Ongeldig bestandsformaat (alleen jpg/png).')
        # Validate actual image format using Pillow (imghdr removed in Python 3.13)
        try:
            pos = foto.tell()
        except Exception:
            pos = None
        try:
            img = Image.open(foto)
            img.verify()  # validate file integrity
            fmt = (img.format or '').upper()
        except Exception:
            raise forms.ValidationError('Kan afbeelding niet lezen. Upload een geldige jpg of png.')
        finally:
            try:
                if pos is not None:
                    foto.seek(pos)
            except Exception:
                pass
        if fmt not in {'JPEG', 'JPG', 'PNG'}:
            raise forms.ValidationError('Alleen jpg of png is toegestaan.')
        return foto


class CatForm(forms.ModelForm):
    class Meta:
        model = Cat
        fields = ['naam', 'geslacht', 'ras', 'leeftijd_maanden', 'omschrijving', 'foto', 'status']
        labels = {
            'naam': 'Naam',
            'geslacht': 'Geslacht',
            'ras': 'Ras',
            'leeftijd_maanden': 'Leeftijd (maanden)',
            'omschrijving': 'Omschrijving',
            'foto': 'Foto',
            'status': 'Status',
        }
