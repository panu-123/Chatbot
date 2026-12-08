from rest_framework import serializers


class AskQuestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500, trim_whitespace=True)

    def validate_question(self, value):
        if not value:
            raise serializers.ValidationError("Enter a question.")
        return value
