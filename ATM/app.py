from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import Account, Transaction
from config import Config
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)


# 登录验证装饰器
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'account_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function


@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        card_number = request.form['card_number']
        pin = request.form['pin']

        account = Account.get_by_card(card_number)

        # 直接比较明文密码
        if account and account['pin'] == pin:
            session['account_id'] = account['id']
            session['card_number'] = account['card_number']
            session['name'] = account['name']
            # 确保存储为浮点数
            session['balance'] = float(account['balance'])
            return redirect(url_for('dashboard'))
        else:
            flash('无效的卡号或PIN码', 'danger')

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    # 确保余额是浮点数
    balance = float(session['balance'])
    return render_template('dashboard.html', account={
        'card_number': session['card_number'],
        'name': session['name'],
        'balance': balance
    })


@app.route('/deposit', methods=['GET', 'POST'])
@login_required
def deposit():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        if amount <= 0:
            flash('存款金额必须大于0', 'danger')
            return redirect(url_for('deposit'))

        # 更新账户余额并转换为浮点数
        current_balance = Account.get_balance(session['account_id'])
        new_balance = current_balance + amount
        Account.update_balance(session['account_id'], new_balance)
        session['balance'] = new_balance

        # 记录交易
        Transaction.create(session['account_id'], 'deposit', amount)
        flash(f'成功存款 ${amount:.2f}', 'success')
        return redirect(url_for('dashboard'))

    return render_template('deposit.html')


@app.route('/withdraw', methods=['GET', 'POST'])
@login_required
def withdraw():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        current_balance = Account.get_balance(session['account_id'])

        if amount <= 0:
            flash('取款金额必须大于0', 'danger')
        elif amount > current_balance:
            flash('余额不足', 'danger')
        else:
            # 更新账户余额并转换为浮点数
            new_balance = current_balance - amount
            Account.update_balance(session['account_id'], new_balance)
            session['balance'] = new_balance

            # 记录交易
            Transaction.create(session['account_id'], 'withdraw', amount)
            flash(f'成功取款 ${amount:.2f}', 'success')
            return redirect(url_for('dashboard'))

    return render_template('withdraw.html')


@app.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer():
    if request.method == 'POST':
        target_card = request.form['target_card']
        amount = float(request.form['amount'])

        # 使用Account类的get_by_card方法
        source_account = Account.get_by_card(session['card_number'])
        target_account = Account.get_by_card(target_card)

        if source_account:
            source_balance = float(source_account['balance'])
        else:
            source_balance = 0.0

        if target_account:
            target_balance = float(target_account['balance'])
        else:
            target_balance = 0.0

        if not target_account:
            flash('目标账户不存在', 'danger')
        elif amount <= 0:
            flash('转账金额必须大于0', 'danger')
        elif amount > source_balance:
            flash('余额不足', 'danger')
        elif source_account['card_number'] == target_card:
            flash('不能转账给自己', 'danger')
        else:
            # 更新源账户
            new_balance_source = source_balance - amount
            Account.update_balance(source_account['id'], new_balance_source)
            session['balance'] = new_balance_source

            # 更新目标账户
            new_balance_target = target_balance + amount
            Account.update_balance(target_account['id'], new_balance_target)

            # 记录交易
            Transaction.create(source_account['id'], 'transfer_out', amount, target_card)
            Transaction.create(target_account['id'], 'transfer_in', amount, source_account['card_number'])
            flash(f'成功向 {target_card} 转账 ${amount:.2f}', 'success')
            return redirect(url_for('dashboard'))

    return render_template('transfer.html')


@app.route('/transactions')
@login_required
def transactions():
    transactions = Transaction.get_by_account(session['account_id'])
    return render_template('transactions.html', transactions=transactions)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)