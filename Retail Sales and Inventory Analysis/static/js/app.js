const currency = new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0});
const number = new Intl.NumberFormat('en-IN');
const $ = (id) => document.getElementById(id);
async function api(path, options={}) {
  const response = await fetch(path, {headers:{'Content-Type':'application/json'}, ...options});
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || body.message || 'Request failed');
  return body;
}
function setStatus(ok, text) { $('status-dot').className = `dot ${ok?'ok':'bad'}`; $('status-text').textContent=text; }
function renderMetrics(data) {
  $('metric-revenue').textContent=currency.format(data.revenue);
  $('metric-orders').textContent=number.format(data.order_count);
  $('metric-products').textContent=number.format(data.product_count);
  $('metric-low').textContent=number.format(data.low_stock_count);
  $('metric-stock-foot').textContent=`${number.format(data.units_in_stock)} units currently on hand`;
}
function renderChart(rows) {
  const chart=$('revenue-chart');
  if (!rows.length) { chart.innerHTML='<div class="empty">No sales recorded yet.</div>'; return; }
  const max=Math.max(...rows.map(x=>Number(x.revenue)),1);
  chart.innerHTML=rows.map(row=>{
    const height=Math.max(5,Number(row.revenue)/max*142);
    const month=new Date(`${row.month}-01T00:00:00`).toLocaleDateString('en-IN',{month:'short',year:'2-digit'});
    return `<div class="bar-group"><span class="bar-value">${currency.format(row.revenue)}</span><div class="bar" style="height:${height}px"></div><span class="bar-label">${month}</span></div>`;
  }).join('');
}
function renderLowStock(rows) {
  const list=$('low-stock-list');
  if (!rows.length) { list.innerHTML='<div class="empty">All products are above their reorder levels.</div>'; return; }
  list.innerHTML=rows.map(p=>{
    const scale=Math.max(Number(p.reorder_level),1);
    const width=Math.min(100,Math.max(8,Number(p.stock)/scale*100));
    return `<div class="stock-row"><div><div class="stock-name">${escapeHtml(p.name)}</div><div class="stock-meta">${escapeHtml(p.sku)} · ${escapeHtml(p.category)}</div></div><span class="stock-pill">${number.format(p.stock)} left</span><div class="track"><div class="fill" style="width:${width}%"></div></div></div>`;
  }).join('');
}
function renderProducts(rows) {
  $('products-body').innerHTML=rows.map(p=>`<tr><td>${escapeHtml(p.sku)}</td><td>${escapeHtml(p.name)}</td><td>${escapeHtml(p.category)}</td><td>${currency.format(p.price)}</td><td>${number.format(p.stock)}</td><td><span class="status ${p.stock_status==='Reorder'?'reorder':'healthy'}">${p.stock_status}</span></td></tr>`).join('') || '<tr><td colspan="6" class="empty">No products found.</td></tr>';
}
function renderOrders(rows) {
  $('orders-body').innerHTML=rows.map(o=>`<tr><td>#${o.id}</td><td>${escapeHtml(String(o.order_date).slice(0,10))}</td><td>${escapeHtml(o.customer_name)}</td><td>${number.format(o.units)}</td><td>${currency.format(o.total)}</td><td><span class="status healthy">Completed</span></td></tr>`).join('') || '<tr><td colspan="6" class="empty">No orders found.</td></tr>';
}
function escapeHtml(value) { return String(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch])); }
async function refresh() {
  try {
    const [health,summary,monthly,low,products,orders]=await Promise.all([
      api('/api/health'),api('/api/summary'),api('/api/reports/monthly'),api('/api/reports/low-stock'),api('/api/products'),api('/api/orders')
    ]);
    setStatus(true,`MySQL ${health.mysql_version} · ${health.schema_name}`);
    renderMetrics(summary); renderChart(monthly); renderLowStock(low); renderProducts(products); renderOrders(orders);
    const customerSelect=$('customer-id');
    const selectedCustomer=customerSelect.value;
    const customers=await api('/api/customers');
    customerSelect.innerHTML=customers.map(c=>`<option value="${c.id}">${escapeHtml(c.name)}</option>`).join('');
    if(selectedCustomer) customerSelect.value=selectedCustomer;
    const productSelect=$('product-id'); const selectedProduct=productSelect.value;
    productSelect.innerHTML=products.filter(p=>p.stock>0).map(p=>`<option value="${p.id}">${escapeHtml(p.name)} · ${p.stock} in stock</option>`).join('');
    if(selectedProduct) productSelect.value=selectedProduct;
  } catch (err) {
    setStatus(false,'Database connection unavailable');
    $('load-error').textContent=`${err.message}. Check MySQL is running, the SQL setup was executed, and your .env settings are correct.`;
    $('load-error').classList.add('show','error');
  }
}
$('order-form').addEventListener('submit',async(event)=>{
  event.preventDefault(); const notice=$('order-notice'); notice.className='notice';
  const payload={customer_id:$('customer-id').value,product_id:$('product-id').value,quantity:$('quantity').value,order_date:$('order-date').value};
  try { const result=await api('/api/orders',{method:'POST',body:JSON.stringify(payload)}); notice.textContent=result.message; notice.className='notice show success'; $('quantity').value=1; await refresh(); }
  catch(err){notice.textContent=err.message;notice.className='notice show error';}
});
$('refresh-button').addEventListener('click',refresh);
$('order-date').value=new Date().toISOString().slice(0,10);
refresh();
