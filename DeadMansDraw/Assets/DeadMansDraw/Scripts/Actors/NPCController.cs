using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Townsfolk: daily routine, greetings that depend on your reputation, panic at gunfire, and conversation.</summary>
    public class NPCController : Actor
    {
        public string id; public CharacterData who; string dialogue; float range, t, wait, scare, barkCd; Vector2 home; int dir = 1; bool sitting, talking; Interactable it; bool wounded;
        public static NPCController Create(Transform root, Placement p)
        {
            var c = Database.Characters[p.id]; var g = new GameObject("NPC " + p.id); g.transform.SetParent(root, false); var n = g.AddComponent<NPCController>(); n.id = p.id; n.who = c; n.displayName = c.displayName; n.team = Team.Civilian; n.hp = n.maxHp = 60; n.home = new Vector2(p.x, p.y); n.range = p.w; n.dialogue = string.IsNullOrEmpty(p.data) ? c.dialogue : p.data; if (n.dialogue == "sit") { n.sitting = true; n.dialogue = c.dialogue; } n.puppet = Puppet.Create(c.sprite, g.transform, p.order != 0 ? p.order : 10); n.puppet.OnFrame = (a, f) => n.Footstep(a, f, .18f); n.Place(n.home, p.flip ? -1 : 1); n.wait = Rng.Range(1, 5f); n.barkCd = Rng.Range(0, 3f); if (c.sprite == "kid") n.body.height = 44;
            n.it = new Interactable { radius = 30, priority = 3, dynamicLabel = () => "Talk to " + n.displayName, enabled = () => !n.dead && n.scare <= 0 && !n.wounded && !string.IsNullOrEmpty(n.dialogue), use = n.Talk }; n.W.AddInteract(n.it); return n;
        }
        public void Talk() { facing = W.player.body.pos.x > body.pos.x ? 1 : -1; Sync(); DialogueManager.I.Begin(dialogue, this); }
        public void SetTalking(bool on) { talking = on; }
        public override void Removed() { W.interact.Remove(it); }
        public override void HearNoise(Vector2 p) { if (Mathf.Abs(p.x - body.pos.x) < 420 && !dead && !W.level.interior) { scare = Rng.Range(4, 7f); dir = p.x > body.pos.x ? -1 : 1; if (Rng.Chance(.4f) && who.fearBarks != null && who.fearBarks.Length > 0) Say(Rng.Pick(who.fearBarks)); } }
        public override void Tick(float dt)
        {
            Common(dt); t += dt; barkCd -= dt; scare -= dt; float want = 0; var pl = W.player.body.pos; float dx = pl.x - body.pos.x; if (wounded) { puppet.Play("cower", 1.5f); body.vel.x = 0; Physics(dt); puppet.Tick(dt); it.pos = body.pos; return; }
            if (talking) { facing = dx > 0 ? 1 : -1; puppet.Play("talk", 3.4f); } else if (scare > 0) { if (scare > 2.2f) { want = dir * 120; facing = dir; puppet.Play("run", 10); if (body.blocked) scare = 2; } else puppet.Play("cower", 2); } else if (sitting) puppet.Play("sit", 1.4f);
            else if (Mathf.Abs(dx) < 46 && Mathf.Abs(pl.y - body.pos.y) < 40 && !(range > 40 && W.DoorAt(body.pos.x))) { facing = dx > 0 ? 1 : -1; puppet.Play("idle", 5); if (barkCd <= 0) { barkCd = Rng.Range(14, 26f); Greet(); } }
            else if (Mathf.Abs(home.x - body.pos.x) > range + 20) { dir = home.x > body.pos.x ? 1 : -1; facing = dir; want = dir * 52; puppet.Play("walk", 8); }
            else if (range > 10) { wait -= range > 40 && W.DoorAt(body.pos.x) ? dt * 5 : dt; if (wait > 0) puppet.Play("idle", 5); else { float tx = home.x + dir * range; if (Mathf.Abs(tx - body.pos.x) < 6 || body.blocked) { dir = -dir; wait = Rng.Range(2, 8f); } else { dir = tx > body.pos.x ? 1 : -1; facing = dir; want = dir * 34; puppet.Play("walk", 6.4f); if (Rng.Chance(dt * .06f)) wait = Rng.Range(1.5f, 5f); } } }
            else puppet.Play("idle", 5); body.vel.x = Mathf.MoveTowards(body.vel.x, want, 700 * dt); Physics(dt); puppet.Tick(dt); it.pos = body.pos;
        }
        void Greet() { var s = State; string[] b = s.Rep(W.level.region) <= -20 || s.wanted > 1 ? who.fearBarks : s.Rep(W.level.region) >= 30 && who.respectBarks != null && who.respectBarks.Length > 0 && Rng.Chance(.6f) ? who.respectBarks : s.Night && who.nightBarks != null && who.nightBarks.Length > 0 ? who.nightBarks : who.barks; if (b != null && b.Length > 0) Say(Rng.Pick(b)); }
        public override void TakeHit(Hit h) { if (wounded || W.Trouble && h.source == W.player || h.source != W.player && h.source != null) return; base.TakeHit(h); if (h.source == W.player) ReputationManager.Crime("shooting " + displayName, 2, body.pos, true); scare = 7; }
        // Named townsfolk are wounded rather than killed, so a stray bullet can never break the story.
        public override void Die(Hit h) { hp = 1; wounded = true; Say("I'm shot... somebody fetch the doctor!", 5); AudioManager.I.PlayAt("hurt", body.pos); ReputationManager.Change(W.level.region, -25); State.honor -= 10; }
    }
}
