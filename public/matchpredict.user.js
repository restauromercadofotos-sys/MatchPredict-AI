// ==UserScript==
// @name         MatchPredict AI · Odds pessoais
// @version      1.0.0
// @description  Consulta privada de fixtures da Football-Data, no máximo duas vezes em sete dias.
// @match        https://restauromercadofotos-sys.github.io/MatchPredict-AI/*
// @connect      football-data.co.uk
// @grant        GM_xmlhttpRequest
// @grant        GM_getValue
// @grant        GM_setValue
// @grant        GM_registerMenuCommand
// @noframes
// ==/UserScript==
(function () {
  'use strict'
  const day = 86400000
  const brazil=GM_getValue('brazil',false)
  GM_registerMenuCommand(brazil?'Usar ligas europeias':'Usar Brasileirão Série A',()=>{
    GM_setValue('brazil',!brazil)
    location.reload()
  })
  const send = (error = '') => window.postMessage({
    type: 'mp.personal.v1', brazil, batch: GM_getValue(brazil?'br':'eu', null), error
  }, location.origin)
  function refresh() {
    const now = Date.now()
    // Tuesday 14 UTC and Friday 18 UTC, after the usual publication windows.
    const week = Math.floor((now - 4*day)/(7*day))*7*day + 4*day
    const slot = [week-3*day+18*3600000, week+day+14*3600000, week+4*day+18*3600000]
      .filter(t => t<=now).at(-1)
    const log = GM_getValue('requests', []).filter(t => t>now-7*day)
    if (log.length>=2 || log.some(t=>t>=slot)) return
    GM_setValue('requests', [...log,now])
    const fail = () => send('Falha na coleta. Nova tentativa na próxima janela permitida.')
    GM_xmlhttpRequest({
      method:'GET', url:'https://football-data.co.uk/'+(brazil?'new_league_fixtures.csv':'fixtures.csv'),
      anonymous:true, timeout:30000,
      onerror:fail, ontimeout:fail,
      onload(r) {
        const modified = Date.parse(/^last-modified:\s*(.+)$/im.exec(r.responseHeaders)?.[1])
        if (r.status!==200 || !Number.isFinite(modified) || modified>Date.now() ||
          r.responseText.length>1000000 || !r.responseText.trim().startsWith(brazil?'Country,League,Date,Time,Home,Away,':'Div,Date,Time,HomeTeam,AwayTeam,') ||
          !r.responseText.includes('B365H,B365D,B365A')) return fail()
        GM_setValue(brazil?'br':'eu',{csv:r.responseText,modified,collected:Date.now()})
        send()
      }
    })
  }
  function check(){
    if(navigator.locks) navigator.locks.request('mp.personal.fetch',refresh)
    else send('Coleta automática requer um navegador com Web Locks.')
  }
  window.addEventListener('message',e=>{
    if(e.origin===location.origin && e.data==='mp.personal.ready') send()
  })
  send()
  check()
  setInterval(check, 1800000)
})()
