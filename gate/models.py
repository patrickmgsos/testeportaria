from django.db import models
from django.contrib.auth.models import User


class Team(models.TextChoices):
    A = 'A', 'Equipe A'
    B = 'B', 'Equipe B'
    C = 'C', 'Equipe C'
    D = 'D', 'Equipe D'


class GateUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    team = models.CharField(max_length=1, choices=Team.choices)
    face_encoding = models.BinaryField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.team})"


class PresenceRecord(models.Model):
    TYPE_CHOICES = [('IN', 'Entrada'), ('OUT', 'Saída')]
    user = models.ForeignKey(GateUser, on_delete=models.SET_NULL, null=True, blank=True)
    manual_username = models.CharField(max_length=150, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    type = models.CharField(max_length=3, choices=TYPE_CHOICES)
    recognized = models.BooleanField(default=False)
    note = models.TextField(blank=True)

    def __str__(self):
        who = self.user.user.username if self.user else self.manual_username
        return f"{who} - {self.type} at {self.timestamp}"
