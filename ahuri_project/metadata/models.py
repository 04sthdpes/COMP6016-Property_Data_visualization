# metadata/models.py
from django.db import models

class Metadata(models.Model):
    file_name = models.CharField(max_length=255)
    title = models.TextField()
    author = models.CharField(max_length=255)
    university = models.CharField(max_length=255)
    publication_date = models.CharField(max_length=100)
    doi = models.CharField(max_length=100)

    def __str__(self):
        return self.file_name

class TableMetadata(models.Model):
    file_name = models.CharField(max_length=255)
    page_number = models.IntegerField()
    caption = models.TextField()
    source = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.file_name} - Page {self.page_number}"
