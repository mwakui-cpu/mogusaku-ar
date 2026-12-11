'use strict';
// Independent review transport: every selection starts from its own authored pose.
class ReviewTransport {
 constructor({sample,show,clock=()=>performance.now(),schedule=f=>requestAnimationFrame(f),cancel=id=>cancelAnimationFrame(id)}){Object.assign(this,{sample,show,clock,schedule,cancel});this.id=null;this.token=0;this.speed=1;this.hold=2000;this.auto=true;}
 stop(){this.token++;if(this.id!==null)this.cancel(this.id);this.id=null;this.phase='paused';}
 select(name,duration,peak){this.stop();this.name=name;this.duration=duration;this.end=Math.min(duration,peak??duration);this.time=0;this.sample(name,0);this.show(this);}
 seek(t){this.stop();this.time=Math.max(0,Math.min(this.duration,t));this.sample(this.name,this.time);this.show(this);}
 reset(){this.stop();this.name='Basic';this.duration=.3;this.end=.3;this.time=.3;this.sample('Basic',.3);this.show(this);}
 play(){this.stop();const token=this.token;this.time=0;this.phase='playing';let prev=this.clock(),heldAt=0;const tick=now=>{if(token!==this.token)return;const dt=Math.max(0,Math.min(100,now-prev));prev=now;if(this.phase==='playing'){this.time=Math.min(this.end,this.time+dt/1000*this.speed);this.sample(this.name,this.time);if(this.time>=this.end-1e-7){this.phase='holding';heldAt=now;}}else if(this.phase==='holding'&&this.auto&&now-heldAt>=this.hold){this.reset();return;}this.show(this);this.id=this.schedule(tick);};this.sample(this.name,0);this.show(this);this.id=this.schedule(tick);}
}
if(typeof module!=='undefined')module.exports=ReviewTransport;
