from django.core.management.base import BaseCommand
from ai.models import FAQ


FAQ_DATA = [
    {
        'question': '助学贷款如何申请？',
        'answer': '申请助学贷款需登录学校学生资助管理系统，填写申请表并上传相关证明材料。具体流程：1.登录系统；2.填写个人信息；3.上传家庭经济困难证明；4.提交申请；5.等待审核；6.签订贷款合同。如有疑问可联系学校资助中心。',
        'category': 'scholarship',
        'keywords': '助学贷款,贷款申请,资助'
    },
    {
        'question': '新生报到流程是怎样的？',
        'answer': '新生报到流程：1.登录报到系统；2.填写个人信息；3.上传身份证正反面照片；4.提交审核；5.等待审核结果；6.审核通过后查看宿舍分配；7.到校后扫码签到；8.领取宿舍钥匙。全程线上办理，到校仅需10分钟完成核验。',
        'category': 'process',
        'keywords': '报到流程,新生报到,报到步骤'
    },
    {
        'question': '宿舍是如何分配的？',
        'answer': '宿舍根据学院、专业和性别统一分配。审核通过后系统会自动分配宿舍号和床位信息。如有特殊需求（如身体原因需要低楼层），请联系宿管中心提前申请协调。宿舍分配结果可在个人中心查看。',
        'category': 'dormitory',
        'keywords': '宿舍分配,宿舍号,床位'
    },
    {
        'question': '军训什么时候开始？',
        'answer': '军训通常在开学后第一周开始，为期约2周。具体安排会通过学院通知发布，请留意系统公告。军训期间需遵守纪律，按时参加训练。建议提前准备防晒霜、水杯、舒适的鞋子等物品。',
        'category': 'military',
        'keywords': '军训,军训安排,训练时间'
    },
    {
        'question': '学费如何缴纳？',
        'answer': '学费和住宿费可以通过以下方式缴纳：1.登录报到系统点击"缴费"；2.选择微信支付或银行卡转账；3.完成支付后系统自动更新状态。缴费截止日期请留意系统通知，逾期未缴将影响报到。',
        'category': 'fee',
        'keywords': '学费,缴费,支付方式'
    },
    {
        'question': '校园卡如何办理和充值？',
        'answer': '校园卡在报到时统一发放，可用于食堂就餐、图书馆借书、门禁通行等。充值方式：1.校园卡自助机；2.微信小程序；3.支付宝生活号。初始密码为身份证后六位，请及时修改。',
        'category': 'campus',
        'keywords': '校园卡,充值,一卡通'
    },
    {
        'question': '食堂在哪里，有哪些菜品？',
        'answer': '学校设有多个食堂，分布在不同校区。菜品丰富，涵盖各地风味，包括川菜、粤菜、湘菜、面食等。支持校园卡和微信支付。食堂开放时间：早餐7:00-9:00，午餐11:00-13:00，晚餐17:00-19:00。',
        'category': 'campus',
        'keywords': '食堂,就餐,餐饮'
    },
    {
        'question': '快递地址怎么填？',
        'answer': '快递地址填写格式：XX省XX市XX区XX路XX号XX大学XX校区XX宿舍。收件人姓名填写你的姓名，联系电话填写注册手机号。学校设有多个快递代收点，收到取件通知后前往对应地点取件。',
        'category': 'campus',
        'keywords': '快递,地址,收件'
    },
    {
        'question': '选课流程是怎样的？',
        'answer': '选课一般在军训结束后开始。流程：1.登录教务系统；2.查看培养方案；3.选择课程；4.确认提交；5.查看课表。注意选课有时间限制，请在规定时间内完成。如有疑问可咨询教务处或辅导员。',
        'category': 'academic',
        'keywords': '选课,课程,教务系统'
    },
    {
        'question': '如何办理户口迁移？',
        'answer': '户口迁移自愿办理。如需迁移，请准备以下材料：1.录取通知书原件；2.身份证原件；3.户口迁移证（由户籍所在地派出所开具）。报到时将材料提交给学院辅导员，由学校统一办理落户手续。',
        'category': 'other',
        'keywords': '户口迁移,落户,户籍'
    },
]


class Command(BaseCommand):
    help = '初始化默认FAQ数据'

    def handle(self, *args, **options):
        created = 0
        for data in FAQ_DATA:
            if not FAQ.objects.filter(question=data['question']).exists():
                FAQ.objects.create(**data)
                created += 1
        self.stdout.write(self.style.SUCCESS(f'成功初始化 {created} 条FAQ数据'))
