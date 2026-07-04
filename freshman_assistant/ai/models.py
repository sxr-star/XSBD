from django.db import models
import json
import uuid


class FAQ(models.Model):
    QUESTION_CATEGORIES = [
        ('scholarship', '助学贷款'),
        ('process', '报到流程'),
        ('dormitory', '宿舍分配'),
        ('military', '军训安排'),
        ('fee', '费用缴纳'),
        ('campus', '校园生活'),
        ('academic', '学业相关'),
        ('other', '其他问题'),
    ]

    question = models.TextField(verbose_name='问题')
    answer = models.TextField(verbose_name='答案')
    category = models.CharField(
        max_length=20,
        choices=QUESTION_CATEGORIES,
        default='other',
        verbose_name='分类'
    )
    embedding = models.BinaryField(blank=True, null=True, verbose_name='向量嵌入')
    keywords = models.CharField(max_length=500, blank=True, verbose_name='关键词')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    view_count = models.IntegerField(default=0, verbose_name='查看次数')
    resolution_count = models.IntegerField(default=0, verbose_name='解决次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '常见问题'
        verbose_name_plural = '常见问题'
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f'{self.category} - {self.question[:30]}'


class AIConversation(models.Model):
    FEEDBACK_CHOICES = [
        ('helpful', '有帮助'),
        ('unhelpful', '无帮助'),
    ]

    student_id = models.IntegerField(blank=True, null=True, verbose_name='学生ID')
    session_id = models.CharField(max_length=64, db_index=True, verbose_name='会话ID')
    user_message = models.TextField(verbose_name='用户消息')
    ai_response = models.TextField(blank=True, verbose_name='AI回复')
    context = models.TextField(blank=True, verbose_name='上下文信息')
    source_faq_id = models.ForeignKey(
        FAQ,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='引用的FAQ'
    )
    confidence_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True,
        verbose_name='置信度得分'
    )
    is_escalated = models.BooleanField(default=False, verbose_name='是否转人工')
    escalation_reason = models.CharField(max_length=200, blank=True, verbose_name='转人工原因')
    feedback = models.CharField(
        max_length=10,
        choices=FEEDBACK_CHOICES,
        blank=True,
        verbose_name='用户反馈'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = 'AI对话记录'
        verbose_name_plural = 'AI对话记录'
        indexes = [
            models.Index(fields=['student_id']),
            models.Index(fields=['session_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['is_escalated']),
        ]

    def __str__(self):
        return f'Session {self.session_id[:8]} - {self.user_message[:30]}'

    def get_context_list(self):
        if self.context:
            try:
                return json.loads(self.context)
            except json.JSONDecodeError:
                return []
        return []

    def set_context_list(self, context_list):
        self.context = json.dumps(context_list, ensure_ascii=False)

    def save(self, *args, **kwargs):
        if not self.session_id:
            self.session_id = str(uuid.uuid4())
        super().save(*args, **kwargs)