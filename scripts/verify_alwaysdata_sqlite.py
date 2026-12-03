"""Два конкурентных проведения в изолированной временной SQLite хостинга."""
from pathlib import Path
import os,json,tempfile,threading,concurrent.futures,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
values=json.loads((root/'.local/alwaysdata.json').read_text())
with tempfile.TemporaryDirectory(prefix='qa-sqlite-',dir=root/'.local') as directory:
    values['SQLITE_PATH']=str(Path(directory)/'qa.sqlite3')
    os.environ.update(values);os.environ['DJANGO_SETTINGS_MODULE']='config.settings'
    import django;django.setup()
    from django.core.management import call_command
    call_command('migrate',verbosity=0,interactive=False)
    from django.contrib.auth import get_user_model
    from django.db import connections
    from django.utils import timezone
    from cashflow.models import BankAccount,CashCategory,PlannedPayment,CashTransaction
    from cashflow.payments import execute_payment
    from decimal import Decimal
    user=get_user_model().objects.create_user('qa.concurrent')
    account=BankAccount.objects.create(owner=user,name='QA account',opening_balance=Decimal('1000.00'))
    category=CashCategory.objects.create(owner=user,name='QA expense',kind='expense')
    payment=PlannedPayment.objects.create(account=account,category=category,due_on=timezone.localdate(),amount=Decimal('45.67'),description='QA single execution')
    barrier=threading.Barrier(2)
    def attempt(n):
        actor=get_user_model().objects.get(pk=user.pk)
        barrier.wait(timeout=10)
        try:return execute_payment(actor,payment.pk,timezone.localdate(),expected_revision=1).pk
        finally:connections.close_all()
    with concurrent.futures.ThreadPoolExecutor(2) as pool:results=list(pool.map(attempt,range(2)))
    count=CashTransaction.objects.count();payment.refresh_from_db()
    assert count==1 and results[0]==results[1]==payment.transaction_id and payment.status=='paid',(count,results)
    assert CashTransaction.objects.get().amount==Decimal('45.67')
    connections.close_all()
    print(json.dumps({'ok':True,'storage':'file SQLite','transaction_mode':'IMMEDIATE','parallel_requests':2,'same_operation_returned':True,'operation_count':count,'amount':'45.67','test_database':'isolated_temporary_database_removed'}))
