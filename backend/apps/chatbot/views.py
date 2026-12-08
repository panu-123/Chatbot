from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.rag.retrieval import retrieve_passages

from .serializers import AskQuestionSerializer


class AskQuestionView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        serializer = AskQuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        passages = retrieve_passages(serializer.validated_data["question"])
        return Response(
            {
                "passages": [
                    self._serialize_passage(result)
                    for result in passages
                ]
            }
        )

    @staticmethod
    def _serialize_passage(result):
        chunk = result["chunk"]
        resource = chunk.document.resource
        return {
            "resource": {
                "id": resource.pk,
                "title": resource.title,
                "description": resource.description,
                "resource_type": resource.resource_type,
                "language": resource.language,
                "category": resource.category,
                "tags": list(resource.tags.values_list("name", flat=True)),
                "original_source": resource.original_source,
            },
            "excerpt": result["excerpt"],
            "page_number": chunk.page_number,
            "start_seconds": chunk.start_seconds,
        }
