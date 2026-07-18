(() => {
  const calculator = document.querySelector('[data-mortgage-calculator]');
  if (!calculator) return;

  const form = calculator.querySelector('#mortgageCalculatorForm');
  const fields = {
    homePrice: calculator.querySelector('#homePrice'),
    downPayment: calculator.querySelector('#downPayment'),
    interestRate: calculator.querySelector('#interestRate'),
    loanTerm: calculator.querySelector('#loanTerm'),
    propertyTax: calculator.querySelector('#propertyTax'),
    homeInsurance: calculator.querySelector('#homeInsurance'),
    hoaDues: calculator.querySelector('#hoaDues'),
    monthlyPmi: calculator.querySelector('#monthlyPmi'),
  };
  const output = {
    downPaymentAmount: calculator.querySelector('#downPaymentAmount'),
    total: calculator.querySelector('#totalMonthlyPayment'),
    principalInterest: calculator.querySelector('#principalInterest'),
    monthlyTax: calculator.querySelector('#monthlyTax'),
    monthlyInsurance: calculator.querySelector('#monthlyInsurance'),
    monthlyHoa: calculator.querySelector('#monthlyHoa'),
    pmi: calculator.querySelector('#pmiPayment'),
    loanAmount: calculator.querySelector('#loanAmount'),
    error: calculator.querySelector('#mortgageCalculatorError'),
  };

  const currency = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  });

  const value = (field) => Number.parseFloat(field.value) || 0;

  function updateDownPayment() {
    const amount = value(fields.homePrice) * value(fields.downPayment) / 100;
    output.downPaymentAmount.textContent = currency.format(amount);
    output.loanAmount.textContent = currency.format(Math.max(value(fields.homePrice) - amount, 0));
  }

  function calculate(event) {
    event.preventDefault();
    output.error.hidden = true;

    const homePrice = value(fields.homePrice);
    const downPercent = value(fields.downPayment);
    const annualRate = value(fields.interestRate);
    const years = value(fields.loanTerm);

    if (homePrice <= 0 || downPercent < 0 || downPercent > 100 || annualRate < 0 || years <= 0) {
      output.error.textContent = 'Enter valid values for the home price, down payment, interest rate, and loan term.';
      output.error.hidden = false;
      return;
    }

    const downAmount = homePrice * downPercent / 100;
    const loanAmount = Math.max(homePrice - downAmount, 0);
    const payments = years * 12;
    const monthlyRate = annualRate / 100 / 12;
    const principalInterest = monthlyRate === 0
      ? loanAmount / payments
      : loanAmount * (monthlyRate * Math.pow(1 + monthlyRate, payments))
        / (Math.pow(1 + monthlyRate, payments) - 1);
    const monthlyTax = homePrice * (value(fields.propertyTax) / 100) / 12;
    const monthlyInsurance = value(fields.homeInsurance) / 12;
    const monthlyHoa = value(fields.hoaDues);
    const monthlyPmi = value(fields.monthlyPmi);
    const total = principalInterest + monthlyTax + monthlyInsurance + monthlyHoa + monthlyPmi;

    output.downPaymentAmount.textContent = currency.format(downAmount);
    output.loanAmount.textContent = currency.format(loanAmount);
    output.principalInterest.textContent = currency.format(principalInterest);
    output.monthlyTax.textContent = currency.format(monthlyTax);
    output.monthlyInsurance.textContent = currency.format(monthlyInsurance);
    output.monthlyHoa.textContent = currency.format(monthlyHoa);
    output.pmi.textContent = currency.format(monthlyPmi);
    output.total.textContent = currency.format(total);
  }

  fields.homePrice.addEventListener('input', updateDownPayment);
  fields.downPayment.addEventListener('input', updateDownPayment);
  form.addEventListener('submit', calculate);
  updateDownPayment();
})();
