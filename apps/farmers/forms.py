from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Farmer, Farm
from .constants import STATE_CHOICES, INDIA_STATES_DISTRICTS


class FarmerRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True)
    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        required=False,
        initial="Tamil Nadu",
        widget=forms.Select(attrs={"class": "form-select", "id": "id_state"})
    )
    district = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_district"})
    )

    class Meta:
        model = Farmer
        fields = ["username", "first_name", "last_name", "email", "phone_number",
                  "district", "state", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "username": "Choose a unique username",
            "first_name": "First name",
            "last_name": "Last name",
            "email": "name@example.com",
            "phone_number": "Mobile phone number",
            "password1": "Create secure password",
            "password2": "Confirm secure password",
        }
        for name, field in self.fields.items():
            if not isinstance(field.widget, forms.Select):
                existing_cls = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"{existing_cls} form-control".strip()
            if name in placeholders:
                field.widget.attrs["placeholder"] = placeholders[name]
        selected_state = (self.data.get("state") if self.data else None) or self.initial.get("state") or "Tamil Nadu"
        districts = INDIA_STATES_DISTRICTS.get(selected_state, INDIA_STATES_DISTRICTS["Tamil Nadu"])
        self.fields["district"].widget.choices = [("", "-- Select District --")] + [(d, d) for d in districts]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.phone_number = self.cleaned_data["phone_number"]
        user.state = self.cleaned_data.get("state", "")
        user.district = self.cleaned_data.get("district", "")
        if commit:
            user.save()
        return user


class FarmerProfileForm(forms.ModelForm):
    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_state"})
    )
    district = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_district"})
    )

    class Meta:
        model = Farmer
        fields = ["first_name", "last_name", "email", "phone_number", "profile_photo",
                  "address", "district", "state", "pincode", "date_of_birth", "aadhaar_number"]
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        selected_state = (self.data.get("state") if self.data else None) or (self.instance.state if self.instance and self.instance.state else "Tamil Nadu")
        districts = INDIA_STATES_DISTRICTS.get(selected_state, INDIA_STATES_DISTRICTS["Tamil Nadu"])
        self.fields["district"].widget.choices = [("", "-- Select District --")] + [(d, d) for d in districts]


class AdminUserCreateForm(FarmerRegistrationForm):
    """Allows administrators to create Farmer, Officer, or Admin accounts."""

    role = forms.ChoiceField(
        choices=Farmer.ROLE_CHOICES,
        initial="farmer",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta(FarmerRegistrationForm.Meta):
        fields = [
            "username", "first_name", "last_name", "email", "phone_number",
            "role", "state", "district", "password1", "password2",
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data.get("role", "farmer")
        user.role = role
        user.is_farmer = role == "farmer"
        user.is_staff = role == "admin"
        if commit:
            user.save()
        return user


class FarmForm(forms.ModelForm):
    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_farm_state"})
    )
    district = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_farm_district"})
    )

    class Meta:
        model = Farm
        fields = ["name", "area_in_acres", "soil_type", "village", "district", "state",
                  "latitude", "longitude", "survey_number", "is_irrigated"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        selected_state = (self.data.get("state") if self.data else None) or (self.instance.state if self.instance and self.instance.state else "Tamil Nadu")
        districts = INDIA_STATES_DISTRICTS.get(selected_state, INDIA_STATES_DISTRICTS["Tamil Nadu"])
        self.fields["district"].widget.choices = [("", "-- Select District --")] + [(d, d) for d in districts]


class AdminUserCreateForm(FarmerRegistrationForm):
    """Allows administrators to create Farmer, Officer, or Admin accounts."""

    role = forms.ChoiceField(
        choices=Farmer.ROLE_CHOICES,
        initial="farmer",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta(FarmerRegistrationForm.Meta):
        fields = [
            "username", "first_name", "last_name", "email", "phone_number",
            "role", "state", "district", "password1", "password2",
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data.get("role", "farmer")
        user.role = role
        user.is_farmer = role == "farmer"
        user.is_staff = role == "admin"
        if commit:
            user.save()
        return user
