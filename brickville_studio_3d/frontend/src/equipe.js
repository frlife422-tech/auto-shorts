// Quem é quem: cor, estação e jeito de se mexer. A ordem é a ordem das estações na sala.
export const EQUIPE = {
  bix: { nome: 'Bix', cargo: 'Gancho e retenção', cor: '#f0892f', gesto: 'agitado' },
  brutus: { nome: 'Brutus', cargo: 'Física e impacto', cor: '#d8473f', gesto: 'forte' },
  diretor: { nome: 'Diretor', cargo: 'História sem som', cor: '#9b6bd3', gesto: 'largo' },
  oops: { nome: 'Prof. Oops', cargo: 'Blender e câmera', cor: '#4fb3a5', gesto: 'agitado' },
  confeiteiro: { nome: 'Confeiteiro', cargo: 'Legendas', cor: '#f08bab', gesto: 'largo' },
  pipoqueiro: { nome: 'Pipoqueiro', cargo: 'Som e ritmo', cor: '#f4b942', gesto: 'agitado' },
  seguranca: { nome: 'Segurança', cargo: 'Auditoria de cena', cor: '#5b8def', gesto: 'forte' },
  policial: { nome: 'Policial', cargo: 'Auditoria de tela', cor: '#3f6fc4', gesto: 'forte' },
  tony: { nome: 'Tony', cargo: 'Aprovação final', cor: '#6fae4f', gesto: 'largo' },
  vo: { nome: 'Vó', cargo: 'Memória do estúdio', cor: '#c58ad6', gesto: 'calmo' },
}
export const nomeDe = q => EQUIPE[q]?.nome ?? (q === 'voce' ? 'Você' : q)
export const corDe = q => EQUIPE[q]?.cor ?? '#cdbf9f'
