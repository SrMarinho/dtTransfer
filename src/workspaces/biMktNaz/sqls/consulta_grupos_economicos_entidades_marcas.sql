select
    c.marca
    ,a.grupo_economico
    ,a.entidade
    ,d.descricao
    ,d.estado
from
    grupos_economicos_entidades as a with(nolock)
join entidades                  as b with(nolock) on b.entidade = a.entidade
join marcas_entidades           as c with(nolock) on c.entidade = a.entidade
join marcas                     as d with(nolock) on d.marca    = c.marca
where a.grupo_economico > 0
