/**
 * components/loan/LoanForm.jsx
 * Multi-section loan application form using react-hook-form.
 * Grouped into: Personal, Credit History, Debt Profile, Loan Details.
 */
import { useForm } from 'react-hook-form'
import { Input, Select, Alert, Spinner } from '../ui'

const SECTIONS = [
  {
    title: 'Personal Information',
    icon:  '👤',
    fields: [
      { name: 'age',              label: 'Age',              type: 'number', min: 18, max: 100 },
      { name: 'annual_income',    label: 'Annual Income (₹)', type: 'number', min: 0 },
      { name: 'employment_years', label: 'Employment Years',  type: 'number', min: 0, step: 0.5 },
    ],
  },
  {
    title: 'Credit History',
    icon:  '📊',
    fields: [
      { name: 'num_credit_lines',     label: 'Open Credit Lines',         type: 'number', min: 0 },
      { name: 'credit_utilization',   label: 'Credit Utilisation (0–1)',   type: 'number', min: 0, max: 1, step: 0.01 },
      { name: 'num_late_payments',    label: 'Late Payments (24 months)', type: 'number', min: 0 },
      { name: 'num_derogatory_marks', label: 'Derogatory Marks',          type: 'number', min: 0 },
      { name: 'payment_history_score',label: 'Payment History Score (0–100)', type: 'number', min: 0, max: 100 },
      { name: 'credit_age_months',    label: 'Credit Age (months)',        type: 'number', min: 0 },
      { name: 'num_accounts',         label: 'Total Accounts',            type: 'number', min: 0 },
      { name: 'num_credit_inquiries', label: 'Credit Inquiries (12 mo)', type: 'number', min: 0 },
    ],
  },
  {
    title: 'Debt & Expenses',
    icon:  '💰',
    fields: [
      { name: 'total_debt',           label: 'Total Outstanding Debt (₹)',  type: 'number', min: 0 },
      { name: 'monthly_expenses',     label: 'Monthly Expenses (₹)',        type: 'number', min: 0 },
      { name: 'savings_balance',      label: 'Savings Balance (₹)',         type: 'number', min: 0 },
      { name: 'loan_to_income_ratio', label: 'Loan-to-Income Ratio',        type: 'number', min: 0, step: 0.01 },
      { name: 'debt_to_income_ratio', label: 'Debt-to-Income Ratio',        type: 'number', min: 0, step: 0.01 },
    ],
  },
  {
    title: 'Loan Request',
    icon:  '📋',
    fields: [
      { name: 'loan_amount', label: 'Loan Amount (₹)', type: 'number', min: 1000 },
    ],
  },
]

const PURPOSES = [
  'Home purchase', 'Home renovation', 'Debt consolidation',
  'Business expansion', 'Education', 'Medical expenses',
  'Vehicle purchase', 'Personal', 'Other',
]

const DEFAULTS = {
  age: 32, annual_income: 720000, employment_years: 5.5,
  num_credit_lines: 4, credit_utilization: 0.28,
  num_late_payments: 1, num_derogatory_marks: 0,
  total_debt: 250000, monthly_expenses: 35000,
  savings_balance: 120000, num_credit_inquiries: 2,
  loan_to_income_ratio: 0.35, debt_to_income_ratio: 0.58,
  payment_history_score: 82, credit_age_months: 72,
  num_accounts: 6, loan_amount: 500000,
  loan_purpose: 'Home renovation',
}

export default function LoanForm({ onSubmit, loading, error }) {
  const { register, handleSubmit, formState: { errors } } = useForm({ defaultValues: DEFAULTS })

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      {SECTIONS.map(section => (
        <div key={section.title} className="card space-y-4">
          <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2">
            <span>{section.icon}</span>
            {section.title}
          </h3>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
            {section.fields.map(field => (
              <Input
                key={field.name}
                label={field.label}
                type={field.type}
                step={field.step || 1}
                min={field.min}
                max={field.max}
                error={errors[field.name]?.message}
                {...register(field.name, {
                  required: 'Required',
                  valueAsNumber: true,
                  min: field.min !== undefined
                    ? { value: field.min, message: `Min ${field.min}` }
                    : undefined,
                  max: field.max !== undefined
                    ? { value: field.max, message: `Max ${field.max}` }
                    : undefined,
                })}
              />
            ))}

            {/* Loan purpose select lives in last section */}
          </div>
          {section.title === 'Loan Request' && (
            <Select
              label="Loan Purpose"
              error={errors.loan_purpose?.message}
              {...register('loan_purpose', { required: 'Required' })}
            >
              {PURPOSES.map(p => <option key={p} value={p}>{p}</option>)}
            </Select>
          )}
        </div>
      ))}

      {error && <Alert type="error" message={error} />}

      <button type="submit" className="btn-primary w-full py-3 text-base" disabled={loading}>
        {loading ? (
          <><Spinner size="sm" /> Analysing your application…</>
        ) : (
          'Get Credit Score'
        )}
      </button>
    </form>
  )
}
