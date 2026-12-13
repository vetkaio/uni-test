export type Role = 'admin' | 'manager' | 'waiter'

export type User = {id: number; email: string; name: string; role: Role; is_active: boolean; created_at: string}

export type MenuItem = {
  id: number
  code: string
  category_id: number
  name: string
  price_cents: number
  is_active: boolean
}

export type Category = {id: number; name: string; position: number; items: MenuItem[]}

export type OrderStatus = 'open' | 'closed' | 'cancelled'

export type OrderChannel = 'hall' | 'takeaway'

export type PaymentMethod = 'cash' | 'card'

export type OrderLine = {
  id: number
  item_id: number
  name: string
  qty: number
  unit_price_cents: number
  amount_cents: number
}

export type Order = {
  id: number
  table_no: number | null
  channel: OrderChannel
  status: OrderStatus
  waiter: {id: number; name: string}
  opened_at: string
  closed_at: string | null
  payment_method: PaymentMethod | null
  total_cents: number
  lines: OrderLine[]
}

export type Feedback = {
  id: number
  author: {name: string; email: string}
  topic: string
  message: string
  status: 'new' | 'answered'
  answer: string | null
  created_at: string
}

export type ModelName = 'gru' | 'naive_week' | 'moving_average'

export type ModelScore = {name: ModelName; title: string; mae: number; rmse: number; wape: number}

export type TrainingRun = {
  run: number
  window: number
  layers: number
  hidden: number
  learning_rate: number
  epochs: number
  val_mae: number
  val_wape: number
  chosen: boolean
}

export type DishQty = {item_id: number; name: string; qty: number}

export type Dashboard = {
  today: string
  open_orders: number
  closed_orders: number
  revenue_cents: number
  top_items: DishQty[]
  forecast_next: {day: string; items: DishQty[]} | null
}

export type ReportSummary = {
  from: string
  to: string
  revenue_cents: number
  qty: number
  days: {day: string; revenue_cents: number; qty: number}[]
  weekdays: {weekday: number; revenue_cents: number}[]
  categories: {category_id: number; name: string; revenue_cents: number; qty: number}[]
  items: {item_id: number; name: string; revenue_cents: number; qty: number}[]
}

export type ForecastOverviewItem = {
  item_id: number
  name: string
  category: string
  last_week_qty: number
  forecast_qty: number
}

export type ForecastOverview = {from: string; to: string; items: ForecastOverviewItem[]}

export type ItemForecast = {
  item: {id: number; name: string; category: string}
  history: {day: string; qty: number}[]
  forecast: {day: string; qty: number}[]
  backtest: {day: string; actual: number; gru: number; naive_week: number; moving_average: number}[]
}

export type ModelVersion = {
  file: string
  title: string
  change: string
  mae: number
  rmse: number
  wape: number
  weekly_wape?: number
}

export type Metrics = {
  data: {from: string; to: string; items: number; rows: number; synthetic: boolean}
  split: {train: [string, string]; validation: [string, string]; test: [string, string]}
  horizon_days: number
  chosen: {window: number; layers: number; hidden: number; learning_rate: number; epochs: number}
  accuracy_percent: number
  weekly_wape?: number
  weekly_accuracy_percent?: number
  scores: ModelScore[]
  models: ModelVersion[]
  runs: TrainingRun[]
  plots: string[]
}

export type DataPassport = {
  source: {name: string; url: string; license: string; currency: string}
  from: string
  to: string
  days: number
  items: number
  rows: number
  daily: {day: string; qty: number}[]
}

export type Upload = {
  id: number
  filename: string
  size_bytes: number
  rows: number
  uploaded_by: {id: number; name: string}
  created_at: string
}

export type DocumentKind = 'sales_report' | 'forecast_report'

export type DocumentFormat = 'xlsx' | 'docx'

export type Document = {
  id: number
  kind: DocumentKind
  format: DocumentFormat
  title: string
  size_bytes: number
  created_by: {id: number; name: string}
  created_at: string
}

export type TrainingRunRow = {
  id: number
  status: 'running' | 'done' | 'failed'
  started_by: {id: number; name: string}
  started_at: string
  finished_at: string | null
  message: string | null
}

export type ApiErrorBody = {error: {code: string; message: string}}

export type TeamRow = {
  user_id: number
  name: string
  role: Role
  open_orders: number
  closed_orders: number
  cancelled_orders: number
  revenue_cents: number
}

export type TeamReport = {from: string; to: string; rows: TeamRow[]; closed_orders: number; revenue_cents: number}

export type SystemStatus = {
  database: string
  tables: {name: string; rows: number}[]
  models: {file: string; size_bytes: number}[]
}
