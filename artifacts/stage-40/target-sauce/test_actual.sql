SELECT jsonb_build_object('seed',seed,'yr',yr,'t',t,
 'legacy',jsonb_build_object('bowls',(legacy).bowls,'order',(legacy).order_at_drop_46),
 'correct',jsonb_build_object('bowls',(correct).bowls,'order',(correct).order_at_drop_46))
FROM stage40_legacy.observed ORDER BY seed,yr,t;
