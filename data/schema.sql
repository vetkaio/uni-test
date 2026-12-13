CREATE TABLE categories (
	id INTEGER NOT NULL, 
	name VARCHAR(80) NOT NULL, 
	position INTEGER NOT NULL, 
	CONSTRAINT pk_categories PRIMARY KEY (id), 
	CONSTRAINT uq_categories_name UNIQUE (name)
);

CREATE TABLE users (
	id INTEGER NOT NULL, 
	email VARCHAR(254) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	role VARCHAR(24) NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_users PRIMARY KEY (id), 
	CONSTRAINT ck_users_email_lower CHECK (email = lower(email)), 
	CONSTRAINT uq_users_email UNIQUE (email), 
	CONSTRAINT ck_users_role CHECK (role IN ('admin', 'manager', 'waiter'))
);

CREATE TABLE documents (
	id INTEGER NOT NULL, 
	kind VARCHAR(24) NOT NULL, 
	format VARCHAR(24) NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	stored_name VARCHAR(64) NOT NULL, 
	size_bytes INTEGER NOT NULL, 
	created_by INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_documents PRIMARY KEY (id), 
	CONSTRAINT ck_documents_size_positive CHECK (size_bytes > 0), 
	CONSTRAINT ck_documents_kind CHECK (kind IN ('sales_report', 'forecast_report')), 
	CONSTRAINT ck_documents_format CHECK (format IN ('xlsx', 'docx')), 
	CONSTRAINT uq_documents_stored_name UNIQUE (stored_name), 
	CONSTRAINT fk_documents_created_by_users FOREIGN KEY(created_by) REFERENCES users (id)
);

CREATE INDEX ix_documents_created_by ON documents (created_by);

CREATE TABLE feedback (
	id INTEGER NOT NULL, 
	user_id INTEGER, 
	author_name VARCHAR(100) NOT NULL, 
	author_email VARCHAR(254) NOT NULL, 
	topic VARCHAR(200) NOT NULL, 
	message TEXT NOT NULL, 
	status VARCHAR(24) NOT NULL, 
	answer TEXT, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_feedback PRIMARY KEY (id), 
	CONSTRAINT ck_feedback_answer_matches_status CHECK ((status = 'answered' AND answer IS NOT NULL) OR (status = 'new' AND answer IS NULL)), 
	CONSTRAINT ck_feedback_author_email_lower CHECK (author_email = lower(author_email)), 
	CONSTRAINT fk_feedback_user_id_users FOREIGN KEY(user_id) REFERENCES users (id), 
	CONSTRAINT ck_feedback_feedback_status CHECK (status IN ('new', 'answered'))
);

CREATE INDEX ix_feedback_user_id ON feedback (user_id);

CREATE TABLE menu_items (
	id INTEGER NOT NULL, 
	code VARCHAR(40) NOT NULL, 
	category_id INTEGER NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	price_cents INTEGER NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	CONSTRAINT pk_menu_items PRIMARY KEY (id), 
	CONSTRAINT ck_menu_items_price_not_negative CHECK (price_cents >= 0), 
	CONSTRAINT uq_menu_items_code UNIQUE (code), 
	CONSTRAINT fk_menu_items_category_id_categories FOREIGN KEY(category_id) REFERENCES categories (id)
);

CREATE INDEX ix_menu_items_category_id ON menu_items (category_id);

CREATE TABLE orders (
	id INTEGER NOT NULL, 
	table_no INTEGER, 
	channel VARCHAR(24) NOT NULL, 
	status VARCHAR(24) NOT NULL, 
	waiter_id INTEGER NOT NULL, 
	opened_at DATETIME NOT NULL, 
	closed_at DATETIME, 
	payment_method VARCHAR(24), 
	CONSTRAINT pk_orders PRIMARY KEY (id), 
	CONSTRAINT ck_orders_table_matches_channel CHECK ((channel = 'hall' AND table_no IS NOT NULL AND table_no > 0) OR (channel = 'takeaway' AND table_no IS NULL)), 
	CONSTRAINT ck_orders_closed_has_payment CHECK ((status = 'closed' AND closed_at IS NOT NULL AND payment_method IS NOT NULL) OR (status <> 'closed' AND closed_at IS NULL AND payment_method IS NULL)), 
	CONSTRAINT ck_orders_channel CHECK (channel IN ('hall', 'takeaway')), 
	CONSTRAINT ck_orders_status CHECK (status IN ('open', 'closed', 'cancelled')), 
	CONSTRAINT fk_orders_waiter_id_users FOREIGN KEY(waiter_id) REFERENCES users (id), 
	CONSTRAINT ck_orders_payment_method CHECK (payment_method IN ('cash', 'card'))
);

CREATE INDEX ix_orders_closed_at ON orders (closed_at);

CREATE INDEX ix_orders_opened_at ON orders (opened_at);

CREATE INDEX ix_orders_status ON orders (status);

CREATE INDEX ix_orders_waiter_id ON orders (waiter_id);

CREATE TABLE training_runs (
	id INTEGER NOT NULL, 
	status VARCHAR(24) NOT NULL, 
	pid INTEGER NOT NULL, 
	started_by INTEGER NOT NULL, 
	started_at DATETIME NOT NULL, 
	finished_at DATETIME, 
	message TEXT, 
	CONSTRAINT pk_training_runs PRIMARY KEY (id), 
	CONSTRAINT ck_training_runs_finished_matches_status CHECK ((status = 'running' AND finished_at IS NULL) OR (status <> 'running' AND finished_at IS NOT NULL)), 
	CONSTRAINT ck_training_runs_run_status CHECK (status IN ('running', 'done', 'failed')), 
	CONSTRAINT fk_training_runs_started_by_users FOREIGN KEY(started_by) REFERENCES users (id)
);

CREATE INDEX ix_training_runs_started_by ON training_runs (started_by);

CREATE INDEX ix_training_runs_status ON training_runs (status);

CREATE TABLE uploads (
	id INTEGER NOT NULL, 
	filename VARCHAR(255) NOT NULL, 
	stored_name VARCHAR(64) NOT NULL, 
	size_bytes INTEGER NOT NULL, 
	rows INTEGER NOT NULL, 
	uploaded_by INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_uploads PRIMARY KEY (id), 
	CONSTRAINT ck_uploads_size_positive CHECK (size_bytes > 0), 
	CONSTRAINT ck_uploads_rows_positive CHECK (rows > 0), 
	CONSTRAINT uq_uploads_stored_name UNIQUE (stored_name), 
	CONSTRAINT fk_uploads_uploaded_by_users FOREIGN KEY(uploaded_by) REFERENCES users (id)
);

CREATE INDEX ix_uploads_uploaded_by ON uploads (uploaded_by);

CREATE TABLE daily_sales (
	id INTEGER NOT NULL, 
	day DATE NOT NULL, 
	item_id INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	revenue_cents INTEGER NOT NULL, 
	CONSTRAINT pk_daily_sales PRIMARY KEY (id), 
	CONSTRAINT uq_daily_sales_day_item UNIQUE (day, item_id), 
	CONSTRAINT ck_daily_sales_qty_not_negative CHECK (qty >= 0), 
	CONSTRAINT ck_daily_sales_revenue_not_negative CHECK (revenue_cents >= 0), 
	CONSTRAINT fk_daily_sales_item_id_menu_items FOREIGN KEY(item_id) REFERENCES menu_items (id)
);

CREATE INDEX ix_daily_sales_day ON daily_sales (day);

CREATE INDEX ix_daily_sales_item_id ON daily_sales (item_id);

CREATE TABLE order_lines (
	id INTEGER NOT NULL, 
	order_id INTEGER NOT NULL, 
	item_id INTEGER NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	unit_price_cents INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	CONSTRAINT pk_order_lines PRIMARY KEY (id), 
	CONSTRAINT ck_order_lines_qty_positive CHECK (qty > 0), 
	CONSTRAINT ck_order_lines_price_not_negative CHECK (unit_price_cents >= 0), 
	CONSTRAINT fk_order_lines_order_id_orders FOREIGN KEY(order_id) REFERENCES orders (id), 
	CONSTRAINT fk_order_lines_item_id_menu_items FOREIGN KEY(item_id) REFERENCES menu_items (id)
);

CREATE INDEX ix_order_lines_item_id ON order_lines (item_id);

CREATE INDEX ix_order_lines_order_id ON order_lines (order_id);
