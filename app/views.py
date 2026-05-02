from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count, Sum
from .models import Repository, Language


@api_view(['GET'])
def repository_statistics(request):
    year = request.query_params.get('year')
    sort_by = request.query_params.get('sort_by')

    if not sort_by:
        sort_by = 'repository_count'

    if not year:
        return Response(
            {'error': 'Year parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        year = int(year)
    except ValueError:
        return Response(
            {'error': 'Year must be a valid integer'},
            status=status.HTTP_400_BAD_REQUEST
        )

    repos_in_year = Repository.objects.filter(created_at__year=year)

    if not repos_in_year.exists():
        return Response({
            'year': year,
            'message': 'No repositories found for this year',
            'top_languages': []
        })

    language_usage = Language.objects.filter(
        repository__in=repos_in_year
    ).values('name').annotate(
        total_size=Sum('size'),
        repository_count=Count('repository', distinct=True)
    ).order_by(f'-{sort_by}')[:5]

    total_size = sum(lang['total_size'] for lang in language_usage)

    results = []
    for idx, lang in enumerate(language_usage, 1):
        percentage = (lang['total_size'] / total_size * 100) if total_size > 0 else 0
        results.append({
            'rank': idx,
            'language': lang['name'],
            'total_size_bytes': lang['total_size'],
            'repository_count': lang['repository_count'],
            'percentage': round(percentage, 2)
        })

    return Response({
        'year': year,
        'total_repositories': repos_in_year.count(),
        'top_languages': results
    })

