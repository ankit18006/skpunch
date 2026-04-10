from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class PunchOrder(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PAPER_TYPE_CHOICES = [
        ('a4', 'A4'),
        ('a3', 'A3'),
        ('letter', 'Letter'),
        ('legal', 'Legal'),
        ('custom', 'Custom'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=20, unique=True)
    client_name = models.CharField(max_length=200)
    paper_type = models.CharField(max_length=20, choices=PAPER_TYPE_CHOICES, default='a4')
    quantity = models.PositiveIntegerField(help_text='Number of sheets')
    punch_holes = models.PositiveIntegerField(default=2, help_text='Number of punch holes (2 or 4)')
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    delivery_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number} - {self.client_name}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            last = PunchOrder.objects.order_by('-id').first()
            num = (last.id + 1) if last else 1
            self.order_number = f"SKP{str(num).zfill(5)}"
        super().save(*args, **kwargs)


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"
