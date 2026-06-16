import os
import json
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from gyms.models import Gym, Amenity, GymImage, Staff
from plans.models import MembershipPlan
from members.models import Member, Subscription

class Command(BaseCommand):
    help = 'Seeds database with dummy data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing existing database records...')
        Subscription.objects.all().delete()
        Member.objects.all().delete()
        MembershipPlan.objects.all().delete()
        Staff.objects.all().delete()
        Amenity.objects.all().delete()
        GymImage.objects.all().delete()
        Gym.objects.all().delete()
        User.objects.all().delete()

        self.stdout.write('Database cleared. Seeding fresh data...')

        # 1. Create Users
        self.stdout.write('Creating users...')
        super_admin_user = User.objects.create_superuser(
            email='superadmin@gymos.com',
            password='GymOS@1234',
            full_name='Super Admin User',
            phone='+91 9999999999'
        )
        
        admin_user = User.objects.create_user(
            email='admin@gymos.com',
            password='GymOS@1234',
            full_name='Ahmedabad Gym Admin',
            phone='+91 8888888888',
            role='admin',
            is_staff=True
        )

        member_user = User.objects.create_user(
            email='member@gymos.com',
            password='GymOS@1234',
            full_name='Jane Doe',
            phone='+91 7777777777',
            role='member'
        )

        # 2. Create Gym
        self.stdout.write('Creating gyms...')
        gym = Gym.objects.create(
            name='Iron Paradise Gym',
            slug='iron-paradise-gym',
            email='info@ironparadise.com',
            phone='+91 7912345678',
            address='101, Titanium Square, SG Highway',
            city='Ahmedabad',
            state='Gujarat',
            pincode='380054',
            description='A state-of-the-art fitness center with top-tier equipment and amenities.',
            logo_url='https://images.unsplash.com/photo-1517838277536-f5f99be501cd?w=120&auto=format&fit=crop&q=60',
            operating_hours={
                "mon": "06:00-22:00",
                "tue": "06:00-22:00",
                "wed": "06:00-22:00",
                "thu": "06:00-22:00",
                "fri": "06:00-22:00",
                "sat": "06:00-20:00",
                "sun": "08:00-14:00"
            },
            created_by=super_admin_user
        )

        # 3. Create Gym Amenities
        self.stdout.write('Creating amenities...')
        amenity_choices = [
            ('cardio', 'Cardio Zone'),
            ('weights', 'Free Weights'),
            ('locker', 'Locker Room'),
            ('shower', 'Showers'),
            ('sauna', 'Sauna Room'),
            ('wifi', 'High-Speed Wi-Fi'),
        ]
        for slug, label in amenity_choices:
            Amenity.objects.create(gym=gym, icon_slug=slug, label=label)

        # 4. Create Gym Staff
        self.stdout.write('Creating staff profiles...')
        Staff.objects.create(
            user=admin_user,
            gym=gym,
            designation='manager',
            is_active=True
        )

        # 5. Create Membership Plans
        self.stdout.write('Creating membership plans...')
        plan_1m = MembershipPlan.objects.create(
            gym=gym,
            name='Basic Monthly',
            description='Standard access to cardio and weight area.',
            price=999.00,
            duration_days=30,
            features=['Cardio Zone Access', 'Free Weights Access', 'Locker Room Access'],
            is_active=True,
            is_featured=False
        )

        plan_3m = MembershipPlan.objects.create(
            gym=gym,
            name='Premium Quarterly',
            description='Our most popular plan with added spa privileges.',
            price=2699.00,
            duration_days=90,
            features=['Cardio Zone Access', 'Free Weights Access', 'Locker Room Access', 'Showers & Sauna Access', '1 Free Personal Trainer Session'],
            is_active=True,
            is_featured=True
        )

        plan_1y = MembershipPlan.objects.create(
            gym=gym,
            name='Elite Annual',
            description='The ultimate fitness journey package.',
            price=8999.00,
            duration_days=365,
            features=['All-Access Gym Privileges', 'Sauna & Steam Bath', 'Unlimited Wi-Fi', 'Free Nutri-Drink of the Day', '5 Free PT Sessions'],
            is_active=True,
            is_featured=False
        )

        # 6. Create Member Profile
        self.stdout.write('Creating member profiles...')
        member = Member.objects.create(
            user=member_user,
            gym=gym,
            date_of_birth='1998-05-15',
            gender='F',
            address='Flat 402, Elite Apartments, Satellite, Ahmedabad',
            emergency_contact_name='John Doe (Father)',
            emergency_contact_phone='+91 9898989898',
            notes='Enjoys high-intensity training. Needs guidance with weights.'
        )

        # 7. Assign Plan (Active Subscription)
        self.stdout.write('Assigning plans / subscriptions...')
        today = timezone.now().date()
        Subscription.objects.create(
            member=member,
            plan=plan_3m,
            start_date=today,
            end_date=today + timedelta(days=plan_3m.duration_days),
            status='active'
        )

        self.stdout.write(self.style.SUCCESS('Database successfully seeded!'))
        self.stdout.write('Super Admin: superadmin@gymos.com / GymOS@1234')
        self.stdout.write('Admin:        admin@gymos.com / GymOS@1234')
        self.stdout.write('Member:       member@gymos.com / GymOS@1234')
