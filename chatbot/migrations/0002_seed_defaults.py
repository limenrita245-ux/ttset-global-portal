from django.db import migrations


def seed_defaults(apps, schema_editor):
    BotSetting = apps.get_model('chatbot', 'BotSetting')
    ChatRule = apps.get_model('chatbot', 'ChatRule')

    BotSetting.objects.get_or_create(
        name='welcome_message',
        defaults={'value': 'Hello, welcome to TTSET GLOBAL LTD. How can I help you today?'},
    )
    BotSetting.objects.get_or_create(
        name='fallback_message',
        defaults={'value': 'Sorry, I do not understand that yet. Please contact TTSET GLOBAL LTD for more help.'},
    )

    default_rules = [
        ('services', 'TTSET GLOBAL LTD offers software development, data analytics, cybersecurity, web development, digital marketing, graphic design, and computer accessories.', 'Services'),
        ('training', 'We offer practical training in areas such as data analytics, software development, cybersecurity, digital marketing, and other ICT skills.', 'Training'),
        ('location', 'TTSET GLOBAL LTD is based in Douala, Cameroon. Please contact the company directly for the exact office address.', 'Contact'),
        ('contact', 'You can contact TTSET GLOBAL LTD through its official phone number, email address, website, or social media pages.', 'Contact'),
    ]

    for keyword, response, category in default_rules:
        ChatRule.objects.get_or_create(
            keyword=keyword,
            defaults={'response': response, 'category': category, 'is_active': True},
        )


def remove_defaults(apps, schema_editor):
    BotSetting = apps.get_model('chatbot', 'BotSetting')
    ChatRule = apps.get_model('chatbot', 'ChatRule')
    BotSetting.objects.filter(name__in=['welcome_message', 'fallback_message']).delete()
    ChatRule.objects.filter(keyword__in=['services', 'training', 'location', 'contact']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_defaults, remove_defaults),
    ]
