from django.shortcuts import render


def show_my_todos(request):

    my_jobs = [
        {"title": "повторить основы django"},
        {"title": "сдать практическую работу"},
        {"title": "выпить горячий кофе"},
    ]

    return render(request, "todo_page.html", {"jobs_list": my_jobs})
