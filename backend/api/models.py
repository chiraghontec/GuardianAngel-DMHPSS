from django.db import models
from django.contrib.auth.models import User
from datetime import datetime

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student_id = models.CharField(max_length=50, unique=True)
    grade = models.CharField(max_length=10)
    institution = models.CharField(max_length=200)
    parent_contact = models.CharField(max_length=15)
    counselor_assigned = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} - {self.student_id}"

class HealthData(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    heart_rate = models.IntegerField(null=True, blank=True)
    steps = models.IntegerField(null=True, blank=True)
    calories_burned = models.IntegerField(null=True, blank=True)
    active_minutes = models.IntegerField(null=True, blank=True)
    sleep_hours = models.FloatField(null=True, blank=True)
    stress_level = models.CharField(max_length=20, choices=[
        ('low', 'Low'), ('medium', 'Medium'), ('high', 'High')
    ], null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_at']

class AudioRecord(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    file_path = models.CharField(max_length=500)
    duration = models.FloatField(null=True, blank=True)
    transcription = models.TextField(blank=True)
    analysis_complete = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

class BullyingIncident(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical')
    ]
    
    STATUS_CHOICES = [
        ('detected', 'Detected'),
        ('reviewing', 'Under Review'),
        ('confirmed', 'Confirmed'),
        ('resolved', 'Resolved'),
        ('false_positive', 'False Positive')
    ]
    
    incident_id = models.CharField(max_length=50, unique=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    audio_record = models.ForeignKey(AudioRecord, on_delete=models.CASCADE, null=True, blank=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='detected')
    description = models.TextField()
    trigger_words = models.JSONField(default=list)
    confidence_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']

class Alert(models.Model):
    ALERT_TYPES = [
        ('bullying_detected', 'Bullying Detected'),
        ('health_anomaly', 'Health Anomaly'),
        ('stress_high', 'High Stress Level'),
        ('pattern_concern', 'Concerning Pattern')
    ]
    
    alert_id = models.CharField(max_length=50, unique=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    incident = models.ForeignKey(BullyingIncident, on_delete=models.CASCADE, null=True, blank=True)
    alert_type = models.CharField(max_length=30, choices=ALERT_TYPES)
    message = models.TextField()
    severity = models.CharField(max_length=20, choices=BullyingIncident.SEVERITY_CHOICES)
    is_read = models.BooleanField(default=False)
    parent_notified = models.BooleanField(default=False)
    counselor_notified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

class IncidentReport(models.Model):
    report_id = models.CharField(max_length=50, unique=True)
    incident = models.OneToOneField(BullyingIncident, on_delete=models.CASCADE)
    recommendations = models.JSONField(default=list)
    action_taken = models.TextField(blank=True)
    follow_up_required = models.BooleanField(default=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-generated_at']
