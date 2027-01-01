/* Read this published summary only. Never infer DOI or mirror state. */
(function(){"use strict";var $=function(id){return document.getElementById(id);};
function text(id,v){var e=$(id);if(e)e.textContent=v;}
function validRate(v){return typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1;}
function pct(v){return (v*100).toFixed(1)+'%';}
function unavailable(){text('evidence-status','Latest summary unavailable or incomplete. Use the numbered report and its source JSON.');text('evidence-deposit','DOI not evaluated');}
fetch('/reports/survival/latest.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).then(function(d){var a=d&&d.aggregate;if(!a||typeof d.title!=='string'||typeof d.date!=='string'||!Number.isFinite(Date.parse(d.date))||!Number.isSafeInteger(a.repositories)||a.repositories<0||!validRate(a.survival_rate)){unavailable();return;}
text('evidence-title',d.title);text('evidence-date',d.date+' · published report');text('evidence-survival',pct(a.survival_rate));text('evidence-repos',a.repositories.toLocaleString('en-US'));
var iv=a.survival_rate_interval_95;text('evidence-interval',iv&&validRate(iv.low)&&validRate(iv.high)&&iv.low<=iv.high?'Reported 95% interval '+pct(iv.low)+'–'+pct(iv.high)+'.':'Interval: consult the report.');
text('evidence-deposit',typeof d.doi==='string'&&/^10\.\d{4,9}\/\S+$/.test(d.doi)?'DOI recorded':'DOI not recorded in summary');text('evidence-status','Numbers read from the published summary for '+d.date+'. Dataset synchronization must be checked separately.');}).catch(unavailable);
})();
