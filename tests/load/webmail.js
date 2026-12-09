import http from 'k6/http';
import { check, sleep, group } from 'k6';

const BASE = __ENV.BASE_URL || 'http://nginx';

export const options = {
  stages: [
    { duration: '30s', target: 10 },   // montée progressive
    { duration: '1m',  target: 30 },   // montée jusqu'à 30 utilisateurs
    { duration: '1m',  target: 30 },   // palier de charge
    { duration: '30s', target: 0 },    // redescente
  ],
  thresholds: {
    http_req_duration: ['p(95)<1000'],   // 95 % des requêtes en moins de 1 s
    http_req_failed:   ['rate<0.01'],    // moins de 1 % d'erreurs
    checks:            ['rate>0.99'],    // 99 % des vérifications réussies
  },
};

export default function () {
  let token;

  group('1. Page de connexion', () => {
    const res = http.get(`${BASE}/?_task=login`);
    check(res, { 'page de connexion : 200': (r) => r.status === 200 });
    const m = (res.body || "").match(/name="_token" value="([^"]+)"/);
    token = m ? m[1] : '';
    check(token, { 'jeton CSRF récupéré': (t) => t.length > 0 });
  });

  group('2. Connexion', () => {
    const res = http.post(`${BASE}/?_task=login`, {
      _token: token, _task: 'login', _action: 'login',
      _timezone: 'Europe/Paris', _url: '', _user: 'alice', _pass: 'alice123',
    });
    // Roundcube redirige vers la boîte de réception après une connexion réussie
    check(res, { 'connexion réussie': (r) => r.status === 200 && r.url.includes('_task=mail') });
  });

  group('3. Boîte de réception', () => {
    const res = http.get(`${BASE}/?_task=mail&_mbox=INBOX`);
    check(res, { 'boîte de réception : 200': (r) => r.status === 200 });
  });

  sleep(Math.random() * 2 + 1);   // temps de lecture humain : 1 à 3 s
}
