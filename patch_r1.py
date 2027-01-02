import os
d=os.path.dirname(os.path.abspath(__file__)); p=d+'/index.html'
s=open(p,encoding='utf-8').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:100])
    s=s.replace(old,new)
# 1. defaults
rep("revokeEnabled: false,","revokeEnabled: false, revokeResendEnabled: true, revokeResendChance: 100, revokeResendMin: 0.8, revokeResendMax: 2, revokeResendMode: 'new', revokeResendTyping: false,")
# 2. logic
a=s.index("    if (chance(state.settings.revokeChance)){\n      var rid = msg.id;"); b=s.index("  return msg;\n}\nfunction maybeMixEmoji(")
s=s[:a]+"""    if (chance(state.settings.revokeChance)){
      var rid = msg.id;
      setTimeout(function(){
        var target = state.messages.filter(function(x){ return x.id === rid; })[0];
        if (target && !target.revoked){
          target.revoked = true;
          save();
          if (!replaceMsgRow(rid)) renderMessages(undefined, { full: true });
          scheduleRevokeResend(target);
        }
      }, 1800 + Math.random() * 1500);
    }
  }
"""+s[b:]
rep("function maybeMixEmoji(text){","""/* 撤回补发：TA 撤回之后，按设置过一会儿再补发一句（原句 / 换一张 / 随机），补发的这句不会再被撤回 */
function scheduleRevokeResend(target){
  var s = state.settings;
  if (!s.revokeResendEnabled || !chance(s.revokeResendChance)) return;
  var lo = Math.min(s.revokeResendMin, s.revokeResendMax), hi = Math.max(s.revokeResendMin, s.revokeResendMax);
  pushTimer(function(){
    var st = state.settings;
    if (st.revokeResendTyping){ setTyping(true); renderMessages(); scrollBottom(true); }
    pushTimer(function(){
      setTyping(false);
      var same = st.revokeResendMode === 'same' || (st.revokeResendMode === 'mix' && Math.random() < 0.5), text = null;
      if (same && target.text) text = target.text;
      if (!text){
        var pool = cardsByType('text', true), other = pool.filter(function(c){ return c.text !== target.text; });
        if (other.length || pool.length) text = pickRandom(other.length ? other : pool).text;
      }
      if (!text){ renderMessages(); return; }
      pushMessage('ta', { type: 'text', text: text, resendOf: target.id, noRevoke: true });
    }, st.revokeResendTyping ? 700 + Math.random() * 700 : 30, 'deliver');
  }, (lo + Math.random() * Math.max(0, hi - lo)) * 1000, 'deliver');
}
function maybeMixEmoji(text){""")
# 3. UI rows
rep("""'<div class="setting-line" id="rowRevokeChance"><span class="sl-label">撤回概率</span><input type="number" id="setRevokeChance" min="0" max="100" value="' + s.revokeChance + '"><span class="tilde">%</span></div>' +""","""'<div class="setting-line" id="rowRevokeChance"><span class="sl-label">撤回概率</span><input type="number" id="setRevokeChance" min="0" max="100" value="' + s.revokeChance + '"><span class="tilde">%</span></div>' +
      swLineHTML('撤回补发', '撤回之后过一会儿再补发一句，像「说错了重发」', 'setRevokeResend', s.revokeResendEnabled !== false, 'rowRevokeResend') +
      '<div class="setting-line" id="rowRevokeResendChance"><span class="sl-label">补发概率</span><input type="number" id="setRevokeResendChance" min="0" max="100" value="' + s.revokeResendChance + '"><span class="tilde">%</span></div>' +
      '<div class="setting-line stacked" id="rowRevokeResendDelay"><span class="sl-label">补发延迟<span class="sl-sub">撤回后隔多久补发，最短 ~ 最长（秒）</span></span><div class="num-pair"><input type="number" id="setRevokeResendMin" min="0" max="60" step="0.1" value="' + s.revokeResendMin + '"><span class="tilde">~</span><input type="number" id="setRevokeResendMax" min="0" max="60" step="0.1" value="' + s.revokeResendMax + '"></div></div>' +
      '<div class="setting-line stacked" id="rowRevokeResendMode"><span class="sl-label">补发内容<span class="sl-sub">重抽一张：换一句新的；同一句：原话再发一遍</span></span><div class="segment" id="segRevokeResend"><button data-v="new"' + (s.revokeResendMode === 'new' || !s.revokeResendMode ? ' class="on"' : '') + '>重抽一张</button><button data-v="same"' + (s.revokeResendMode === 'same' ? ' class="on"' : '') + '>同一句</button><button data-v="mix"' + (s.revokeResendMode === 'mix' ? ' class="on"' : '') + '>随机</button></div></div>' +
      swLineHTML('补发前显示「正在输入」', '补发之前先出现一下输入中', 'setRevokeResendTyping', s.revokeResendTyping === true, 'rowRevokeResendTyping') +""")
rep("bindNumber('setRevokeChance', 'revokeChance', 0, 100, true);\ntoggleRow('rowRevokeChance', state.settings.revokeEnabled);","""bindNumber('setRevokeChance', 'revokeChance', 0, 100, true);
  var syncRevokeRows = function(){
    var on = state.settings.revokeEnabled, rs = on && state.settings.revokeResendEnabled !== false;
    toggleRow('rowRevokeChance', on); toggleRow('rowRevokeResend', on);
    ['rowRevokeResendChance', 'rowRevokeResendDelay', 'rowRevokeResendMode', 'rowRevokeResendTyping'].forEach(function(id){ toggleRow(id, rs); });
  };
  bindSwitch('setRevokeResend', 'revokeResendEnabled', syncRevokeRows);
  bindNumber('setRevokeResendChance', 'revokeResendChance', 0, 100, true);
  bindNumber('setRevokeResendMin', 'revokeResendMin', 0, 60, false);
  bindNumber('setRevokeResendMax', 'revokeResendMax', 0, 60, false);
  bindSwitch('setRevokeResendTyping', 'revokeResendTyping');
  $$('#segRevokeResend button', root).forEach(function(b){ b.addEventListener('click', function(){ state.settings.revokeResendMode = b.dataset.v; save(); $$('#segRevokeResend button', root).forEach(function(x){ x.classList.toggle('on', x === b); }); }); });
  syncRevokeRows();""")
rep("bindSwitch('setRevoke', 'revokeEnabled', function(){ toggleRow('rowRevokeChance', state.settings.revokeEnabled); });","bindSwitch('setRevoke', 'revokeEnabled', function(){ if (typeof syncRevokeRows === 'function') syncRevokeRows(); });")
open(p,'w',encoding='utf-8').write(s)
print('r1 ok')
