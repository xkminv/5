from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from .models import Post, Author, Category
from .filters import PostFilter
from .forms import PostForm

class PostList(ListView):
    model = Post; ordering = '-created_at'; template_name = 'news_list.html'; context_object_name = 'posts'; paginate_by = 10
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_author'] = self.request.user.groups.filter(name='authors').exists() if self.request.user.is_authenticated else False
        context['categories'] = Category.objects.all() # Передаем категории в шаблон
        return context

class CategoryList(ListView):
    model = Post; template_name = 'category_list.html'; context_object_name = 'category_posts'; paginate_by = 10
    def get_queryset(self):
        self.category = Category.objects.get(id=self.kwargs['pk'])
        return Post.objects.filter(categories=self.category).order_by('-created_at')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_not_subscriber'] = self.request.user not in self.category.subscribers.all()
        context['category'] = self.category
        return context

@login_required
def subscribe(request, pk):
    category = Category.objects.get(id=pk)
    category.subscribers.add(request.user)
    return redirect('category_list', pk=pk)

class PostSearch(ListView):
    model = Post; template_name = 'search.html'; context_object_name = 'posts'
    def get_queryset(self):
        self.filterset = PostFilter(self.request.GET, super().get_queryset())
        return self.filterset.qs
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs); context['filterset'] = self.filterset; return context

class PostDetail(DetailView): model = Post; template_name = 'post_detail.html'; context_object_name = 'post'

class NewsCreate(PermissionRequiredMixin, CreateView):
    permission_required = ('news.add_post',); model = Post; form_class = PostForm; template_name = 'post_edit.html'
    def form_valid(self, form):
        p = form.save(commit=False); p.post_type = 'NW'; a, _ = Author.objects.get_or_create(user=self.request.user)
        p.author = a; return super().form_valid(form)
class ArticleCreate(PermissionRequiredMixin, CreateView):
    permission_required = ('news.add_post',); model = Post; form_class = PostForm; template_name = 'post_edit.html'
    def form_valid(self, form):
        p = form.save(commit=False); p.post_type = 'AR'; a, _ = Author.objects.get_or_create(user=self.request.user)
        p.author = a; return super().form_valid(form)
class PostUpdate(PermissionRequiredMixin, UpdateView): permission_required = ('news.change_post',); model = Post; form_class = PostForm; template_name = 'post_edit.html'
class PostDelete(PermissionRequiredMixin, DeleteView): permission_required = ('news.delete_post',); model = Post; template_name = 'post_delete.html'; success_url = reverse_lazy('post_list')
class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'profile.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs); context['is_not_author'] = not self.request.user.groups.filter(name='authors').exists(); return context
@login_required
def upgrade_me(request):
    user = request.user; authors_group = Group.objects.get(name='authors')
    if not request.user.groups.filter(name='authors').exists(): authors_group.user_set.add(user); Author.objects.get_or_create(user=user)
    return redirect('profile')
