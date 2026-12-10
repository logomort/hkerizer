# HKerizer 改動頁面

本檔是 `SKILL.md` 的一部分，只在用家要求改動頁面時讀取；建立及說明頁面的時機見 `SKILL.md`「輸出」。

頁面是定稿全文，每處改動一個下拉選單，外層 `<span class="chg">` 的 `data-note` 寫明原因和條文編號（把滑鼠移到改動處或點按時顯示）：
- **改寫：** 兩至三個合乎文意的寫法，首項是定稿用字，末項「保留原文：…」；同一個詞按文意給不同選項（「優化課程」可選完善、改良、更新；「優化系統」可選改良、提升、改善）。
- **誇張但有意思的句子：** 首項是改寫，另設「刪去」（`value=""`）和「保留原文」。
- **刪去**（完全沒有資訊時）：首項 `value=""` 顯示原文（紅色刪除線），次項「保留原文」。
- 只為實際改動設選單，選項不可加入原文沒有的內容；頂部三個按鈕切換檢視：「標示改動」（預設，可選擇寫法）、「定稿」（按用家所選顯示，不加標示）、「原文」；切換不影響用家所選。「複製定稿」按用家所選複製。

```html
<style>
.chg{position:relative;border-radius:4px;background:#d8f0dc}
.chg select{position:absolute;inset:0;width:100%;opacity:0;cursor:pointer;font:inherit}
.chg.del{background:none;color:#b42318;text-decoration:line-through}
.chg.kept{background:#f3e8c8}
.chg:focus-within{outline:2px solid #1a73e8}
#draft:not(.mark) .chg{background:none;color:inherit;text-decoration:none;outline:0}
#draft.clean .chg.del,#draft:not(.mark) select{display:none}
[aria-pressed=true]{font-weight:bold}
.key{font-style:italic;color:#666;border-bottom:1px solid #ccc;padding-bottom:8px}
#draft.mark .chg:hover::after,#draft.mark .chg:focus-within::after{content:attr(data-note);position:absolute;left:0;top:calc(100% + 2px);z-index:2;width:max-content;max-width:260px;background:#222;color:#fff;font-size:13px;padding:4px 8px;border-radius:4px;pointer-events:none;text-decoration:none}
</style>
<button data-v="mark" aria-pressed="true">標示改動</button><button data-v="clean">定稿</button><button data-v="orig">原文</button> <button id="copy">複製定稿</button>
<p class="key">綠底：已改寫，按一下可選擇其他寫法。紅色刪除線：建議刪去，按一下可保留。黃底：保留原文。把滑鼠移到改動處或點按，可查看依據。</p>
<div id="draft" class="mark">
<p><span class="chg" data-note="用語誇張、堆砌，改寫得平實（第 6 條）"><select data-orig="聯會依灣而建，業緣相近，情誼相親。"><option>聯會在港灣成立，會員業務相近，情誼深厚。</option><option value="">刪去</option><option value="聯會依灣而建，業緣相近，情誼相親。">保留原文</option></select></span>雙方亦將持續<span class="chg" data-note="「優化」意思含糊，建議改寫（第 29 條）"><select data-orig="優化"><option>完善</option><option>改良</option><option>更新</option><option value="優化">保留原文：優化</option></select></span>課程內容。</p>
</div>
<script>
const d=document.getElementById('draft'),s=[...d.querySelectorAll('select')],b=[...document.querySelectorAll('[data-v]')];
const r=x=>{const o=d.className==='orig',v=o?x.dataset.orig:x.value,c=x.parentNode;c.firstChild.textContent=v||x.dataset.orig;c.classList.toggle('del',!o&&v==='');c.classList.toggle('kept',!o&&v===x.dataset.orig)};
s.forEach(x=>{x.before(document.createElement('span'));x.onchange=()=>r(x);r(x)});
b.forEach(y=>y.onclick=()=>{d.className=y.dataset.v;s.forEach(r);b.forEach(z=>z.setAttribute('aria-pressed',z===y))});
document.getElementById('copy').onclick=()=>{const c=d.cloneNode(true);c.querySelectorAll('.chg').forEach((x,i)=>x.replaceWith(s[i].value));navigator.clipboard.writeText(c.innerText.trim())};
</script>
```
