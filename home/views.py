from datetime import datetime, timedelta, timezone

import requests
from django.conf import settings
from django.http import HttpRequest
from django.shortcuts import render


def home_view(request: HttpRequest):
    if request.method != 'POST':
        return render(request, 'home.html')

    city = request.POST.get('city', '').strip()
    if not city:
        return render(request, 'home.html', {'status': 'not_found'})

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {'q': city, 'appid': settings.WEATHER_API_KEY, 'units': 'metric'}

    try:
        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 404:
            return render(request, 'home.html', {'status': 'not_found'})
        response.raise_for_status()

        data = response.json()
        local_tz = timezone(timedelta(seconds=data['timezone']))
        date_time = datetime.fromtimestamp(data['dt'], tz=local_tz)
        temp = data['main']['temp']
        visibility = data.get('visibility')

        context = {
            'status': 'success',
            'city': data['name'],
            'country': data.get('sys', {}).get('country', '-'),
            'date_time': date_time.strftime('%d %b %Y, %I:%M %p'),
            'temp': round(temp),
            'temp_F': round(temp * 9 / 5 + 32, 1),
            'description': data['weather'][0]['description'].title(),
            'icon': data['weather'][0]['icon'],
            'humidity': data['main']['humidity'],
            'feels_like': round(data['main']['feels_like']),
            'wind': round(data['wind']['speed'] * 3.6, 1),
            'visibility': f"{visibility / 1000:.1f} km" if visibility is not None else '-',
        }
        return render(request, 'home.html', context)

    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
        return render(request, 'home.html', {'status': 'error'})