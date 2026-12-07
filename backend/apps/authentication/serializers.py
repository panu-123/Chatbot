from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "account_type",
            "is_active",
            "date_joined",
        )
        read_only_fields = fields


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        style={"input_type": "password"},
    )
    account_type = serializers.ChoiceField(
        choices=(
            (User.AccountType.TEACHER, "Teacher"),
            (User.AccountType.STUDENT, "Student"),
        ),
        error_messages={
            "invalid_choice": (
                "Public registration is limited to Teacher and Student accounts. "
                "Employee accounts must be created by an authorized administrator."
            )
        },
    )

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name", "account_type")

    def validate(self, attrs):
        candidate = User(
            email=attrs["email"],
            first_name=attrs["first_name"],
            last_name=attrs["last_name"],
            account_type=attrs["account_type"],
        )
        try:
            validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": error.messages}) from error
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class EmployeeCreationSerializer(RegistrationSerializer):
    account_type = serializers.ChoiceField(
        choices=((User.AccountType.EMPLOYEE, "Employee"),),
    )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        attrs["email"] = User.objects.normalize_email(attrs["email"])
        user = authenticate(
            request=self.context.get("request"),
            email=attrs["email"],
            password=attrs["password"],
        )
        if user is None:
            raise serializers.ValidationError("Invalid email or password.")
        attrs["user"] = user
        return attrs
