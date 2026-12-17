# Python Imports
from datetime import date
from django.db import models
from django.core.exceptions import ValidationError

# Local Imports
from .mixins import FileDeleteMixin
from administration.models import CustomUser

class DateFields(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


def validate_phone_number(value):
    if not isinstance(value, int):
        raise ValidationError('Phone must be an integer.')
    if len(str(abs(value))) != 10:
        raise ValidationError('Phone number must be exactly 10 digits.')


class MarriageProfile(DateFields):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female')
    ]

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    head_of_the_family_name = models.CharField(max_length=200)
    first_name = models.CharField(max_length=200)
    last_name = models.CharField(max_length=200)
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES, default='Male')
    height_feet = models.PositiveIntegerField(blank=True, null=True)
    height_inches = models.PositiveIntegerField(blank=True, null=True)
    color = models.CharField(max_length=10, blank=True, null=True)
    education = models.CharField(max_length=500)
    father_name = models.CharField(max_length=200)
    mother_name = models.CharField(max_length=200)
    date_of_birth = models.DateField()
    age = models.IntegerField(blank=True, null=True)
    time_of_birth = models.TimeField(blank=True, null=True)
    blood_group = models.CharField(max_length=5, blank=True, null=True)
    gotra = models.CharField(max_length=100, blank=True, null=True)
    native_village = models.CharField(max_length=500, blank=True, null=True)
    district = models.CharField(max_length=500)
    tehsil = models.CharField(max_length=500, blank=True, null=True)
    current_address =  models.TextField()
    phone_number = models.CharField(unique=True, max_length=10)
    business_address = models.TextField(blank=True, null=True)
    business_phone_number = models.CharField(max_length=10, blank=True, null=True)
    marriage_profile_pic = models.ImageField(upload_to='marriage_profile_pics')

    # def age(self):
    #     today = date.today()
    #     age = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
    #     return age
        
    def save(self, *args, **kwargs):
        today = date.today()
        self.age = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Marriage Profile'
        verbose_name_plural = 'Marriage Profiles'

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

class CandidateProfile(DateFields):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female')
    ]

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    candidate_name = models.CharField(max_length=500) 
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES, default='Male')
    height = models.CharField(max_length=50)
    color = models.CharField(max_length=10, blank=True, null=True)
    education = models.CharField(max_length=500)
    occupation = models.CharField(max_length=500, blank=True, null=True)
    annual_income = models.CharField(max_length=100, blank=True, null=True)
    father_name = models.CharField(max_length=200)
    date_of_birth = models.DateField()
    age = models.IntegerField(blank=True, null=True)
    time_of_birth = models.TimeField(blank=True, null=True)
    # blood_group = models.CharField(max_length=5, blank=True, null=True)
    is_manglik = models.BooleanField(default=False)
    gotra = models.CharField(max_length=100, blank=True, null=True)
    birth_place = models.CharField(max_length=500)
    father_or_guardian_occupation = models.CharField(max_length=500)
    city = models.CharField(max_length=500, null=True)
    current_address =  models.TextField()
    pincode = models.CharField(max_length=6, blank=True, null=True)
    phone_number = models.CharField(max_length=10, unique=True)
    whatsapp_phone_number = models.CharField(max_length=10, unique=True, blank=True, null=True)
    email_id = models.EmailField(blank=True, null=True)
    partner_preference = models.CharField(max_length=500, blank=True, null=True)
    if_candidate_is_widow_widower_divorced_or_disabled = models.CharField(max_length=500, blank=True, null=True)
    marriage_profile_pic = models.ImageField(upload_to='marriage_profile_pics')

    # def age(self):
    #     today = date.today()
    #     age = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
    #     return age
        
    def save(self, *args, **kwargs):
        today = date.today()
        self.age = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Marriage Profile'
        verbose_name_plural = 'Marriage Profiles'

    def __str__(self):
        return f'{self.candidate_name}'


class CommunityNewspaper(DateFields):
    title = models.CharField(max_length=500, default='सरयूपारीण ब्राह्मण संदेश')
    edition_name = models.CharField(max_length=500, help_text="e.g., वर्ष 12, अंक 4 - विशेषांक")
    edition_date = models.DateField()
    description = models.TextField(blank=True, null=True)
    cover_image = models.ImageField(upload_to='newspaper_covers', blank=True, null=True)
    pdf_file = models.FileField(upload_to='newspapers', blank=True, null=True)
    external_url = models.URLField(blank=True, null=True, help_text="Online link for external flipbook or Drive view")
    is_featured = models.BooleanField(default=False)
    pages_count = models.PositiveIntegerField(default=12, blank=True, null=True)

    class Meta:
        verbose_name = 'Community Newspaper'
        verbose_name_plural = 'Community Newspapers'
        ordering = ['-edition_date']

    def __str__(self):
        return f'{self.title} - {self.edition_name}'


class JobVacancy(DateFields):
    JOB_TYPES = [
        ('Full time', 'Full time'),
        ('Part time', 'Part time'),
        ('Contract', 'Contract'),
        ('Work from home', 'Work from home'),
    ]
    CATEGORY_CHOICES = [
        ('Office & Admin', 'Office & Admin'),
        ('Home & Care', 'Home & Care'),
        ('Retail & Delivery', 'Retail & Delivery'),
        ('Skilled Trades', 'Skilled Trades'),
        ('Education', 'Education'),
        ('Medical & Health', 'Medical & Health'),
        ('IT & Digital', 'IT & Digital'),
        ('Accounting & Finance', 'Accounting & Finance'),
        ('Religious & Trust', 'Religious & Trust'),
        ('Other', 'Other'),
    ]

    poster = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='job_vacancies')
    role = models.CharField(max_length=200)
    category = models.CharField(max_length=60, choices=CATEGORY_CHOICES, default='Other')
    openings = models.PositiveIntegerField(default=1)
    organisation = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=200)
    job_type = models.CharField(max_length=30, choices=JOB_TYPES, default='Full time')
    description = models.TextField()
    key_responsibilities = models.TextField(blank=True)
    experience_range = models.CharField(max_length=100, blank=True)
    salary_range = models.CharField(max_length=100, blank=True)
    perks_benefits = models.TextField(blank=True)
    is_open = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Job Post'
        verbose_name_plural = 'Job Posts'

    def __str__(self):
        return self.role


class JobQuestion(models.Model):
    FIELD_TYPES = [
        ('text', 'Short answer'),
        ('long', 'Long answer'),
        ('number', 'Number'),
        ('phone', 'Phone'),
        ('email', 'Email'),
        ('choice', 'Choice'),
    ]

    vacancy = models.ForeignKey(JobVacancy, on_delete=models.CASCADE, related_name='questions')
    label = models.CharField(max_length=300)
    field_type = models.CharField(max_length=20, choices=FIELD_TYPES, default='text')
    choices = models.TextField(blank=True, help_text='One option per line')
    required = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['position', 'id']

    def choice_list(self):
        return [line.strip() for line in (self.choices or '').splitlines() if line.strip()]


class JobApplication(DateFields):
    NOTICE_PERIOD_CHOICES = [
        ('Immediate', 'Immediate'),
        ('Within 7 Days', 'Within 7 Days'),
        ('Within 15 Days', 'Within 15 Days'),
        ('1 Month', '1 Month'),
        ('2 Months', '2 Months'),
        ('More than 2 Months', 'More than 2 Months'),
    ]

    vacancy = models.ForeignKey(JobVacancy, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='job_applications')
    full_legal_name = models.CharField(max_length=200, blank=True, default='')
    contact_number = models.CharField(max_length=20, blank=True, default='')
    current_address = models.TextField(blank=True, default='')
    permanent_address = models.TextField(blank=True, default='')
    online_profile = models.CharField(max_length=300, blank=True, default='')
    total_experience = models.CharField(max_length=80, blank=True, default='')
    relevant_experience = models.CharField(max_length=80, blank=True, default='')
    expected_salary = models.CharField(max_length=80, blank=True, default='')
    notice_period = models.CharField(max_length=40, choices=NOTICE_PERIOD_CHOICES, default='Immediate', blank=True)
    academics = models.CharField(max_length=200, blank=True, default='')
    resume = models.FileField(upload_to='job_resumes', blank=True, null=True)

    class Meta:
        unique_together = ('vacancy', 'applicant')
        ordering = ['-created_at']


class JobAnswer(models.Model):
    application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(JobQuestion, on_delete=models.CASCADE, related_name='answers')
    value = models.TextField(blank=True)


class ArticleRequest(DateFields):
    STATUS_CHOICES = [
        ('pending', 'Pending review'),
        ('question', 'Question asked'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]

    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='article_requests')
    topic = models.CharField(max_length=300)
    details = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Article Request'
        verbose_name_plural = 'Article Requests'

    def __str__(self):
        return self.topic


class ArticleRequestImage(models.Model):
    request = models.ForeignKey(ArticleRequest, on_delete=models.CASCADE, related_name='pictures')
    image = models.ImageField(upload_to='article_requests')


class ArticleRequestComment(models.Model):
    request = models.ForeignKey(ArticleRequest, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='article_comments')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

