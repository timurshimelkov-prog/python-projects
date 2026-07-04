from django.shortcuts import render, get_object_or_400, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import Article, Comment
from .forms import ArticleForm, CommentForm


# 1. Список всех статей (доступно всем)
def article_list(request):
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'blog/article_list.html', {'articles': articles})


# 2. Детали статьи и добавление комментариев (доступно всем, комменты — авторизованным)
def article_detail(request, pk):
    article = get_object_or_400(Article, pk=pk)
    comments = article.comments.all().order_by('created_at')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.author = request.user
            comment.save()
            return redirect('article_detail', pk=article.pk)
    else:
        form = CommentForm()

    return render(request, 'blog/article_detail.html', {
        'article': article,
        'comments': comments,
        'form': form
    })


# 3. Создание статьи (только для авторизованных)
@login_required
def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            return redirect('article_list')
    else:
        form = ArticleForm()
    return render(request, 'blog/article_form.html', {'form': form, 'action': 'Создать'})


# 4. Редактирование статьи (только автор)
@login_required
def article_update(request, pk):
    article = get_object_or_400(Article, pk=pk)
    if article.author != request.user:
        raise PermissionDenied  # Ошибка 403 Forbidden

    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect('article_detail', pk=article.pk)
    else:
        form = ArticleForm(instance=article)
    return render(request, 'blog/article_form.html', {'form': form, 'action': 'Редактировать'})


# 5. Удаление статьи (только автор)
@login_required
def article_delete(request, pk):
    article = get_object_or_400(Article, pk=pk)
    if article.author != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        article.delete()
        return redirect('article_list')
    return render(request, 'blog/article_confirm_delete.html', {'article': article})