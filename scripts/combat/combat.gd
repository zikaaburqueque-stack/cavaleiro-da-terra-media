extends RefCounted
## Utilitários de combate: aplica um golpe (retângulo) a todos os alvos do time oposto.
##
## info: {
##   "dano": float, "kb": Vector2 (já orientado), "atordoa": float, "origem": Node,
##   "dir": int (lado de onde veio o golpe), "critico": bool, "tipo": "corte"/"impacto"/"magia"/"flecha",
##   "imparavel": bool (ignora bloqueio), "projetil": bool
## }


static func strike(source: Node, rect: Rect2, info: Dictionary, hit_list: Array, target_group: String) -> Array:
	var results := []
	for t in source.get_tree().get_nodes_in_group(target_group):
		if t in hit_list or not is_instance_valid(t) or t.dead:
			continue
		if rect.intersects(t.get_hurt_rect()):
			hit_list.append(t)
			var r: String = t.receive_hit(info)
			results.append([t, r])
	return results


static func make(source: Node, dano: float, kb: Vector2, atordoa: float, tipo := "corte") -> Dictionary:
	var dir := 1
	if "facing" in source:
		dir = source.facing
	return {"dano": dano, "kb": Vector2(kb.x * dir, kb.y), "atordoa": atordoa, "origem": source, "dir": dir,
			"critico": false, "tipo": tipo, "imparavel": false, "projetil": false}


static func nearest(source: Node2D, group: String, max_dist := 99999.0) -> Node2D:
	var best: Node2D = null
	var bd := max_dist
	for t in source.get_tree().get_nodes_in_group(group):
		if t.dead:
			continue
		var d := source.global_position.distance_to(t.global_position)
		if d < bd:
			bd = d
			best = t
	return best
