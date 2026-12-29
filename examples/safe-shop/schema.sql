create table users (
  id serial primary key,
  email text not null unique,
  password_hash text not null,
  role text not null default 'user' check (role in ('user', 'admin')),
  session_version int not null default 1
);

create table products (
  id serial primary key,
  name text not null,
  price_cents int not null check (price_cents > 0)
);

create table orders (
  id serial primary key,
  user_id int references users (id) on delete set null,
  product_id int not null references products (id),
  quantity int not null check (quantity between 1 and 100),
  total_cents int not null check (total_cents > 0),
  paid boolean not null default false
);
