from django.db import models

class User(models.Model):
    name = models.CharField(max_length=10)

    def __str__(self):
        return self.name

class Message(models.Model):
    user = models.ForeignKey(User, on_delete= models.CASCADE)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)


    def __str__(self):
        return f'{self.user.name}: {self.text[:30]}'
