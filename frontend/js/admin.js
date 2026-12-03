import { api, query } from './api.js';
import { $, boot, page, content, esc, money, date, field, formError, bindForm, values, action, toast, heading, empty, pager, confirmDialog, statuses, clearErrors, bindPriceInput } from './ui.js';
import { orderTable, bindOrderActions } from './order-ui.js';
const categories=[[1,'CPU'],[2,'RAM'],[3,'VGA'],[4,'PSU']];
const categoryName=id=>categories.find(([key])=>key===id)?.[1]||'';
const table=(headers,rows)=>`<div class="table-wrap"><table><thead><tr>${headers.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`;

async function products(){
  content.innerHTML=heading('Sản phẩm','Quản lý linh kiện, giá bán và tồn kho.','<button type="button" data-testid="admin-product-add-button">Thêm sản phẩm</button>')+`<section id="product-editor" class="panel admin-form" hidden></section><form id="admin-product-search-form" class="admin-toolbar" novalidate>${formError('admin-product-search')}<div class="field search"><label for="admin-product-search">Tên sản phẩm</label><input id="admin-product-search" name="search" aria-describedby="admin-product-search-error" placeholder="Tìm theo tên sản phẩm…" data-testid="admin-product-search-input"><p id="admin-product-search-error" class="field-error" data-testid="admin-product-search-error" role="alert" hidden></p></div>${field('admin-product-filter','category_id','Danh mục',{options:[['','Tất cả danh mục'],...categories]})}${field('admin-product-filter','min_price','Giá từ (₫)',{inputmode:'numeric'})}${field('admin-product-filter','max_price','Giá đến (₫)',{inputmode:'numeric'})}<button type="submit" data-testid="admin-product-search-button">Tìm kiếm</button><button type="button" class="secondary" data-testid="admin-product-filter-reset-button">Xóa bộ lọc</button></form><p class="muted" data-testid="admin-products-count" id="products-count"></p><div id="product-results" data-testid="admin-products-results"></div><div id="product-pagination"></div>`;
  for(const key of ['min','max'])bindPriceInput($(`#admin-product-filter-${key}-price`));
  function readFilters(){
    const filters=values($('#admin-product-search-form'));
    for(const key of ['min_price','max_price'])filters[key]=filters[key].replaceAll(',','');
    return filters;
  }
  let currentPage=1;
  let appliedFilters=readFilters();
  async function load(pageNumber=1,filters=appliedFilters){
    currentPage=pageNumber;
    const data=(await api('/products?'+query({page:pageNumber,...filters}))).data;
    appliedFilters=filters;
    if(!data.items.length && data.total && pageNumber>1){await load(pageNumber-1,filters);return;}
    $('#products-count').textContent=`${data.total} sản phẩm đang bán`;
    $('#product-results').innerHTML=data.items.length?table(['Sản phẩm','Danh mục','Giá bán','Tồn kho','Thao tác'],data.items.map(product=>`<tr data-testid="admin-product-row-${product.id}"><td><strong data-testid="admin-product-name-${product.id}">${esc(product.name)}</strong><small>${esc(product.brand)}</small></td><td>${categoryName(product.category_id)}</td><td class="amount" data-testid="admin-product-price-${product.id}">${money(product.price)}</td><td data-testid="admin-product-stock-${product.id}">${product.stock}</td><td><div class="actions"><button type="button" class="secondary small" data-edit="${product.id}" data-testid="admin-product-edit-button-${product.id}">Sửa</button><button type="button" class="danger small" data-delete="${product.id}" data-testid="admin-product-delete-button-${product.id}">Xóa</button></div></td></tr>`).join('')):empty('Không tìm thấy sản phẩm phù hợp');
    $('#product-results').querySelectorAll('[data-edit]').forEach(button=>{button.onclick=()=>editor(data.items.find(p=>p.id===Number(button.dataset.edit)));});
    $('#product-results').querySelectorAll('[data-delete]').forEach(button=>{button.onclick=()=>action(button,async()=>{if(!await confirmDialog('Xóa sản phẩm này khỏi danh sách đang bán? Đơn hàng cũ vẫn được giữ nguyên.'))return;const result=await api(`/admin/products/${button.dataset.delete}`,{method:'DELETE'});$('#product-editor').hidden=true;await load(currentPage);toast(result.message);});});
    pager($('#product-pagination'),data,load);
  }
  function editor(product={name:'',brand:'',category_id:1,description:'',price:'',stock:0}){
    const panel=$('#product-editor');panel.hidden=false;
    panel.innerHTML=`<h2>${product.id?'Sửa sản phẩm':'Thêm sản phẩm'}</h2><form id="admin-product-form" novalidate>${formError('admin-product')}<div class="form-grid">${field('admin-product','name','Tên sản phẩm',{value:product.name,full:true})}${field('admin-product','category_id','Danh mục',{options:categories,value:product.category_id})}${field('admin-product','brand','Hãng',{value:product.brand})}${field('admin-product','price','Giá bán (₫)',{type:'number',value:product.price,hint:'Từ 1.000 đến 500.000.000 ₫.'})}${field('admin-product','stock','Tồn kho',{type:'number',value:product.stock,hint:'Từ 0 đến 9.999.'})}${field('admin-product','description','Mô tả',{type:'textarea',value:product.description,full:true})}</div><div class="actions"><button type="submit" data-testid="admin-product-submit-button">Lưu sản phẩm</button><button type="button" class="secondary" data-testid="admin-product-cancel-button">Đóng form</button></div></form>`;
    bindForm('admin-product-form',async form=>{const result=await api(product.id?`/admin/products/${product.id}`:'/admin/products',{method:product.id?'PUT':'POST',body:values(form,['category_id','price','stock'])});panel.hidden=true;await load(product.id?currentPage:1);toast(result.message);});
    $('[data-testid="admin-product-cancel-button"]').onclick=()=>{panel.hidden=true;};
    $('#admin-product-name').focus();
  }
  $('[data-testid="admin-product-add-button"]').onclick=()=>editor();
  bindForm('admin-product-search-form',()=>load(1,readFilters()));
  $('[data-testid="admin-product-filter-reset-button"]').onclick=event=>action(event.currentTarget,async()=>{
    const form=$('#admin-product-search-form');
    clearErrors(form);
    form.reset();
    await load(1,readFilters());
  });
  await load();
}

async function inventory(){
  const products=[];let next=1;
  while(true){const data=(await api(`/products?page_size=50&page=${next}`)).data;products.push(...data.items);if(products.length>=data.total)break;next++;}
  content.innerHTML=heading('Nhập kho','Tạo phiếu nhập để bổ sung tồn kho. Phiếu đã tạo không thể sửa hoặc xóa.')+`<section class="panel admin-form"><h2>Tạo phiếu nhập</h2><form id="inventory-form" novalidate>${formError('admin-inventory')}<div class="form-grid">${field('admin-inventory','product_id','Sản phẩm',{options:[['','Chọn sản phẩm'],...products.map(p=>[p.id,p.name])],full:true})}${field('admin-inventory','quantity','Số lượng nhập',{type:'number',value:1,hint:'Từ 1 đến 1.000.'})}${field('admin-inventory','unit_cost','Giá nhập mỗi sản phẩm (₫)',{type:'number',hint:'Từ 1.000 đến 500.000.000 ₫.'})}${field('admin-inventory','note','Ghi chú',{type:'textarea',full:true})}</div><button type="submit" data-testid="admin-inventory-submit-button">Tạo phiếu nhập</button></form></section><h2>Lịch sử nhập kho</h2><p id="receipt-count" class="muted" data-testid="admin-inventory-count"></p><div id="receipt-results" data-testid="admin-inventory-results"></div><div id="receipt-pagination"></div>`;
  async function load(pageNumber=1){const data=(await api(`/admin/receipts?page=${pageNumber}`)).data;$('#receipt-count').textContent=`${data.total} phiếu nhập`;$('#receipt-results').innerHTML=data.items.length?table(['Phiếu','Sản phẩm','Số lượng','Giá nhập','Ghi chú','Ngày nhập'],data.items.map(r=>`<tr data-testid="admin-inventory-row-${r.id}"><td>#${r.id}</td><td>${esc(products.find(p=>p.id===r.product_id)?.name||`Sản phẩm #${r.product_id}`)}</td><td data-testid="admin-inventory-quantity-${r.id}">${r.quantity}</td><td class="amount" data-testid="admin-inventory-cost-${r.id}">${money(r.unit_cost)}</td><td>${esc(r.note)}</td><td data-testid="admin-inventory-date-${r.id}">${date(r.created_at)}</td></tr>`).join('')):empty('Chưa có phiếu nhập kho.');pager($('#receipt-pagination'),data,load);}
  bindForm('inventory-form',async form=>{const result=await api('/admin/receipts',{method:'POST',body:values(form,['product_id','quantity','unit_cost'])});form.reset();await load();toast(result.message);});await load();
}

async function orders(){
  content.innerHTML=heading('Đơn hàng','Xác nhận, giao hàng và theo dõi trạng thái từng đơn.')+`<form id="admin-order-filter-form" class="admin-toolbar" novalidate>${formError('admin-orders')}${field('admin-orders','status','Trạng thái',{options:[['','Tất cả trạng thái'],...Object.entries(statuses)]})}<button type="submit" data-testid="admin-orders-filter-button">Lọc đơn hàng</button></form><p id="orders-count" class="muted" data-testid="admin-orders-count"></p><div id="order-results" data-testid="admin-orders-results"></div><div id="order-pagination"></div>`;
  async function load(pageNumber=1){const data=(await api('/orders?'+query({page:pageNumber,status:$('#admin-orders-status').value}))).data;$('#orders-count').textContent=`${data.total} đơn hàng`;$('#order-results').innerHTML=data.items.length?orderTable(data.items):empty('Không có đơn hàng ở trạng thái này.');bindOrderActions($('#order-results'),()=>load(pageNumber));pager($('#order-pagination'),data,load);}
  bindForm('admin-order-filter-form',()=>load());await load();
}

async function users(){
  content.innerHTML=heading('Người dùng','Khóa hoặc mở khóa tài khoản khách hàng.')+'<p id="users-count" class="muted" data-testid="admin-users-count"></p><div id="user-results" data-testid="admin-users-results"></div><div id="user-pagination"></div>';
  async function load(pageNumber=1){const data=(await api(`/admin/users?page=${pageNumber}`)).data;$('#users-count').textContent=`${data.total} tài khoản`;$('#user-results').innerHTML=table(['Người dùng','Email','Vai trò','Trạng thái','Thao tác'],data.items.map(person=>`<tr data-testid="admin-user-row-${person.id}"><td data-testid="admin-user-name-${person.id}">${esc(person.name)}</td><td>${esc(person.email)}</td><td>${person.role==='ADMIN'?'Quản trị viên':'Khách hàng'}</td><td><span class="badge ${person.is_locked?'cancelled':'completed'}" data-testid="admin-user-status-${person.id}">${person.is_locked?'Đã khóa':'Đang hoạt động'}</span></td><td>${person.role==='CUSTOMER'?`<button type="button" class="${person.is_locked?'secondary':'danger'} small" data-user="${person.id}" data-testid="admin-user-${person.is_locked?'unlock':'lock'}-button-${person.id}">${person.is_locked?'Mở khóa':'Khóa tài khoản'}</button>`:'—'}</td></tr>`).join(''));
    $('#user-results').querySelectorAll('[data-user]').forEach(button=>{button.onclick=()=>action(button,async()=>{const person=data.items.find(p=>p.id===Number(button.dataset.user));if(!person.is_locked&&!await confirmDialog(`Khóa tài khoản ${person.email}?`))return;const result=await api(`/admin/users/${person.id}/lock`,{method:'PUT',body:{is_locked:!person.is_locked}});await load(pageNumber);toast(result.message);});});pager($('#user-pagination'),data,load);
  }await load();
}

async function dashboard(){
  const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
  const start=today.slice(0,4)+'-01-01';
  const palette=['#245aca','#246540','#d97706','#a52c36','#6d28d9','#0891b2','#be185d','#4f46e5','#65a30d','#475569'];
  content.innerHTML=heading('Tổng quan & báo cáo','Doanh thu từ các đơn hoàn thành. Khoảng ngày báo cáo được tính theo UTC.')+`<section class="panel"><form id="report-form" class="admin-toolbar" novalidate>${formError('admin-report')}${field('admin-report','from','Từ ngày',{type:'date',value:start})}${field('admin-report','to','Đến ngày',{type:'date',value:today})}${field('admin-report','group_by','Nhóm theo',{options:[['day','Ngày'],['month','Tháng']]})}<button type="submit" data-testid="admin-report-submit-button">Xem báo cáo</button></form><div class="report-total" data-testid="admin-report-total-amount" id="revenue-total">—</div><p class="report-caption">Tổng doanh thu trong khoảng đã chọn</p><div id="revenue-chart" data-testid="admin-report-revenue-chart"></div><div id="revenue-results" data-testid="admin-report-revenue-results"></div></section><div class="dashboard-grid"><section><h2>10 sản phẩm bán chạy</h2><div id="top-chart" data-testid="admin-report-top-chart"></div><div id="top-results" data-testid="admin-report-top-results"></div></section><section><h2>Sản phẩm sắp hết hàng</h2><form id="low-stock-form" class="admin-toolbar" novalidate>${formError('admin-low-stock')}${field('admin-low-stock','threshold','Tồn kho tối đa',{type:'number',value:5})}<button type="submit" data-testid="admin-low-stock-submit-button">Xem tồn kho</button></form><div id="low-results" data-testid="admin-low-stock-results"></div><div id="low-pagination"></div></section></div>`;
  const fromInput=$('#admin-report-from'),toInput=$('#admin-report-to');
  const syncDateBounds=()=>{
    if(toInput.value){fromInput.max=toInput.value;if(fromInput.value>toInput.value)fromInput.value=toInput.value;}
    if(fromInput.value)toInput.min=fromInput.value;
  };
  syncDateBounds();fromInput.onchange=syncDateBounds;toInput.onchange=syncDateBounds;
  async function report(){
    const fields=values($('#report-form'));
    const [revenue,top]=await Promise.all([api('/admin/reports/revenue?'+query(fields)),api('/admin/reports/top-products?'+query({from:fields.from,to:fields.to}))]);
    const totalRevenue=revenue.data.reduce((sum,row)=>sum+row.revenue,0);
    $('#revenue-total').textContent=money(totalRevenue);
    const maxRev=Math.max(...revenue.data.map(row=>row.revenue),1);
    $('#revenue-chart').innerHTML=revenue.data.length?`<div class="chart-bars" aria-label="Biểu đồ doanh thu theo kỳ">${revenue.data.map(row=>`<div class="chart-bar-row"><span>${row.period.split('-').reverse().join('/')}</span><div class="chart-track"><div class="chart-fill" style="width:${Math.round(row.revenue/maxRev*100)}%"></div></div><strong class="amount">${money(row.revenue)}</strong></div>`).join('')}</div>`:'';
    $('#revenue-results').innerHTML=revenue.data.length?table(['Kỳ','Số đơn hoàn thành','Doanh thu'],revenue.data.map(row=>`<tr data-testid="admin-report-revenue-row-${row.period}"><td>${row.period.split('-').reverse().join('/')}</td><td data-testid="admin-report-order-count-${row.period}">${row.order_count}</td><td class="amount" data-testid="admin-report-revenue-amount-${row.period}">${money(row.revenue)}</td></tr>`).join('')):empty('Không có doanh thu trong khoảng ngày này.');
    const topTotal=top.data.reduce((sum,row)=>sum+row.revenue,0);
    if(top.data.length&&topTotal>0){
      let acc=0;
      const slices=top.data.map((row,i)=>{const pct=row.revenue/topTotal*100,startPct=acc;acc+=pct;return `${palette[i%palette.length]} ${startPct.toFixed(2)}% ${acc.toFixed(2)}%`;});
      $('#top-chart').innerHTML=`<div class="pie-wrap"><div class="pie-chart" role="img" aria-label="Biểu đồ tròn tỷ trọng doanh thu 10 sản phẩm bán chạy" style="background:conic-gradient(${slices.join(',')})"></div><ul class="pie-legend">${top.data.map((row,i)=>`<li><span class="pie-dot" style="background:${palette[i%palette.length]}"></span><span class="pie-label" title="${esc(row.product_name)}">${esc(row.product_name)}</span><strong>${(row.revenue/topTotal*100).toFixed(1)}%</strong></li>`).join('')}</ul></div>`;
    }else{$('#top-chart').innerHTML='';}
    $('#top-results').innerHTML=top.data.length?table(['Sản phẩm','Đã bán','Doanh thu'],top.data.map(row=>`<tr data-testid="admin-report-top-row-${row.product_id}"><td>${esc(row.product_name)}</td><td data-testid="admin-report-top-quantity-${row.product_id}">${row.quantity}</td><td class="amount" data-testid="admin-report-top-amount-${row.product_id}">${money(row.revenue)}</td></tr>`).join('')):'<div class="empty-state" data-testid="admin-report-top-empty-message">Chưa có sản phẩm bán ra trong khoảng ngày này.</div>';
  }
  async function lowStock(pageNumber=1){const data=(await api('/admin/inventory/low-stock?'+query({page:pageNumber,threshold:$('#admin-low-stock-threshold').value}))).data;$('#low-results').innerHTML=data.items.length?table(['Sản phẩm','Tồn kho'],data.items.map(product=>`<tr data-testid="admin-low-stock-row-${product.id}"><td>${esc(product.name)}</td><td data-testid="admin-low-stock-quantity-${product.id}">${product.stock}</td></tr>`).join('')):'<div class="empty-state" data-testid="admin-low-stock-empty-message">Không có sản phẩm dưới ngưỡng tồn kho đã chọn.</div>';pager($('#low-pagination'),data,lowStock,'low-stock-pagination');}
  bindForm('report-form',report);bindForm('low-stock-form',()=>lowStock());await Promise.all([report(),lowStock()]);
}
boot(()=>({'admin-dashboard':dashboard,'admin-products':products,'admin-inventory':inventory,'admin-orders':orders,'admin-users':users})[page]());
