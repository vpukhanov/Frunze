using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Frunze.ResidentMap;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    /// <summary>Local schedules, independent of the frame clock. Only this
    /// component interprets the lighting controller's civil time. Existing
    /// crossings and the separate on-board passenger pool keep their leases.</summary>
    internal sealed class ResidentDay
    {
        const int Morning=1,Day=2,Evening=4,Night=8;
        const int Open=Morning|Day|Evening,All=Open|Night;
        readonly District district;
        readonly StreetLife street;
        readonly FootTraffic space;
        readonly List<Walker> active;
        readonly List<Group> groups=new(140);
        int period;
        float recheck;
        bool pending,observed;
        Vector2 previousView;
        int sequence;

        sealed class Group
        {
            public Walker first,second;
            public int mask;
            public bool present;
        }

        static int Period(float hour,float night)
        {
            float h=Repeat(hour,24);
            if(h<5.55f || h>=21.7f || night>=.8f)return 3;
            if(h<10.8f)return 0;
            if(h<17)return 1;
            return 2;
        }

        public ResidentDay(District district,FootTraffic space,List<Walker> active)
        {
            this.district=district;
            this.space=space;
            this.active=active;
            street=district.GetComponent<StreetLife>();
            period=Period(district.LocalHour,district.Night);
            // Keep the footbridge in use. Give the older pavement walkers
            // different shifts, with fewer through journeys late at night.
            for(int i=0;i<active.Count;i++)
            {
                var w=active[i];
                if(w.crossing!=null || w.partner!=null && w.speaker<0)continue;
                int shift=i<6?i==4?All:Open:(i%7) switch
                {
                    0=>All,
                    1=>Morning|Evening,
                    2=>Day|Evening,
                    3=>Morning|Day,
                    4=>Morning,
                    5=>Day,
                    _=>Evening
                };
                if(w.idle)shift=Open;
                groups.Add(new Group{first=w,second=w.partner,mask=shift,present=true});
            }
            foreach(var group in groups)if((group.mask & (1<<period))==0)Remove(group);

            // Fractions mark the first point on a route. Negative means
            // returning. Each subsequent trip begins at the last stop reached.
            // Ilyinskaya, two entrances, the Frunze 53 kiosk and the river.
            Trip(Neighbours,5,All,-.73f,1.23f);
            Trip(SouthShops,0,Morning|Day,.11f,1.43f);
            Trip(ToSwings,1,Day|Evening,.13f,1.16f,7);
            Trip(Overlook,4,Day|Evening,.68f,1.07f);
            Trip(Sandpit,3,Open,.84f,1.24f);
            Trip(Swings,2,Day|Evening,.83f,1.11f,6);
            Trip(Groceries,5,Open,-.15f,1.32f);
            Trip(Bridge,0,Morning|Evening,.81f,1.48f);
            Trip(FromWork,2,Morning|Night,.32f,1.42f);

            // Work shifts, lunch, waiting at Dyadkovo and a quiet walk
            // from the stop after the shops have closed.
            Trip(ClinicShift,2,Morning|Evening,.24f,1.49f);
            Trip(Restaurant,1,Day|Evening,.93f,1.26f,0);
            Trip(Lunch,0,Day,.92f,1.41f);
            Trip(Coffee,5,Day|Evening,.85f,1.16f);
            Trip(ToTheBus,3,All,.961f,1.46f);
            Trip(FromTheBus,0,Morning|Day,.15f,1.45f);
            Trip(Avenue,4,Evening|Night,.061f,1.06f);
            Trip(AfterWork,1,Evening,-.94f,1.26f);
            Trip(AcrossYard,2,Morning|Night,-.29f,1.44f);
            Trip(ThroughYard,4,Day|Evening,-.60f,1.11f);

            // Pairs share one itinerary. Styles six and seven are pupils
            // with a shorter stride who always travel with a caregiver.
            Trip(EastYard,2,Open,.21f,1.15f,6);
            Trip(MeetFriends,3,Evening,-.36f,1.12f,5);
            Trip(SchoolWalk,1,Morning|Day,.83f,1.26f,7);
            Trip(EastBench,5,Day|Evening,.71f,1.21f);
            Trip(ToPlay,1,Day|Evening,.73f,1.15f,7);
            Trip(ToPark,4,Day|Evening,.64f,1.03f);
            Trip(Parcel,0,Open,-.83f,1.36f);
            Trip(Errands,3,Day|Evening,.92f,1.30f);
            Trip(Meeting,1,Open,.89f,1.21f,2);
            Trip(ThroughPark,5,Morning|Day,.93f,1.33f);
            Trip(UnderTrees,3,Day|Evening,.68f,1.16f);

            // Lebedevskaya 26, kindergarten No. 99, the pickup centres
            // on Leskova and the homeward walk through Frunze 49.
            Trip(Kindergarten,1,Morning|Evening,.54f,1.13f,6);
            Trip(SchoolRun,0,Morning|Evening,.84f,1.16f,7);
            Trip(Class,3,Morning|Day,.21f,1.06f,6);
            Trip(Teaching,2,Morning|Evening,.91f,1.42f);
            Trip(LongShift,4,Morning|Night,.86f,1.29f);
            Trip(Collect,5,Open,.72f,1.31f);
            Trip(Deliver,2,Day|Evening,-.71f,1.41f);
            Trip(NightWalk,0,Evening|Night,-.64f,1.34f);
            Trip(Homeward,5,Open,-.41f,1.28f);
        }

        Walker Make(ResidentRoute route,int model,float initial,float speed,int side)
        {
            sequence++;
            var w=new Walker
            {
                model=model,scale=model==6?.648f:model==7?.736f:ResidentMesh.Size(model),
                alternate=model<6 && (route==SchoolRun || route==ToSwings || route==ThroughYard ||
                    route==ToTheBus || route==FromWork || route==SouthShops || route==Collect ||
                    route==EastYard || route==Parcel || route==UnderTrees || route==ToPark ||
                    route==Class || route==Meeting || route==NightWalk || route==Teaching),
                pace=speed,clock=3.75f+sequence*1.167f,cycle=Repeat(.14f+sequence*.37f,1)
            };
            // Continue through a shared entrance or public space instead
            // of always turning around at the first destination.
            var via=route==SchoolRun || route==Teaching?AfterGate:
                    route==FromTheBus?AfterWork:
                    route==AfterWork?FromTheBus:
                    route==Deliver?Collect:
                    route==ThroughPark?Meeting:
                    route==MeetFriends?EastYard:
                    route==Overlook?Swings:
                    route==Avenue?ToTheBus:
                    route==FromWork?Bridge:null;
            w.routine=new ResidentRoutine(w,route,initial,side,via);
            return w;
        }

        void Trip(ResidentRoute route,int model,int shift,float initial,float speed,int friend=-1)
        {
            var group=new Group {mask=shift,first=Make(route,model,initial,speed,friend>=0?-1:0)};
            if(friend>=0)
            {
                group.second=Make(route,friend,initial,speed,1);
                group.first.routine.companion=group.second;
                group.second.routine.companion=group.first;
            }
            groups.Add(group);
            if((shift & (1<<period))!=0 && !Add(group,false,default,default))pending=true;
        }

        void Remove(Group group)
        {
            group.present=false;
            active.Remove(group.first);
            if(group.second!=null)active.Remove(group.second);
        }

        // Allow a change behind the camera or beyond the draw distance.
        // Keep nearby actors through a sudden lighting-preset change until
        // they leave the shot. Aerial and stationary cameras are supported.
        static bool InView(Walker w,Vector2 eye,Vector2 facing)
        {
            var d=w.position-eye;
            float sq=d.sqrMagnitude;
            return sq<145*145 && (sq<5*5 || Vector2.Dot(d,facing)>-3.5f);
        }

        bool Add(Group group,bool live,Vector2 eye,Vector2 facing)
        {
            var a=group.first;
            var b=group.second;
            for(int i=0;i<(a.routine==null?1:25);i++)
            {
                float adjust=Ceil(i*.5f)*.035f*(i%2==0?1:-1);
                a.routine?.Place(period,adjust);
                b?.routine?.Place(period,adjust);
                if(!space.Space(a.position,active) || b!=null && !space.Space(b.position,active))continue;
                if(live && (InView(a,eye,facing) || b!=null && InView(b,eye,facing)))continue;
                active.Add(a);
                if(b!=null)active.Add(b);
                return group.present=true;
            }
            return false;
        }

        public void Step(Vector2 eye,float dt)
        {
            if(dt<=0)return;
            // A cut to a different block has no previous frame to preserve.
            // Populate the destination immediately. A normal walk, ride or
            // change of the clock still waits until a group leaves the shot.
            bool continuous=observed && (eye-previousView).sqrMagnitude<40*40;
            previousView=eye;
            observed=true;
            UpdateSchedule(eye,dt,district.LocalHour,district.Night,continuous);
        }

        // Keep civil time separate from elapsed animation time. A change
        // of lighting preset must not advance footsteps while paused.
        internal void Synchronize(Vector2 eye,float dt,float hour,float night)
            =>UpdateSchedule(eye,dt,hour,night,true);

        void UpdateSchedule(Vector2 eye,float dt,float hour,float night,bool continuous)
        {
            if(dt<=0)return;
            int next=Period(hour,night);
            if(period!=next)
            {
                period=next;
                pending=true;recheck=0;
                foreach(var group in groups)
                {
                    if(!group.present || group.first.routine==null)continue;
                    if((group.mask & (1<<period))==0)
                    {
                        group.first.routine.Homeward();
                        group.second?.routine.Homeward();
                    }
                    else
                    {
                        group.first.routine.Continue();
                        group.second?.routine.Continue();
                    }
                }
            }
            if(!pending || (continuous && (recheck-=dt)>0))return;
            // Free old positions before checking space for the incoming shift.
            if(!continuous)
                foreach(var old in groups)
                    if(old.present && (old.mask & (1<<period))==0)Remove(old);
            recheck=.34f;
            pending=false;
            var forward=street && street.observer?Survey.Plan(street.observer.transform.forward):Vector2.zero;
            foreach(var group in groups)
            {
                bool wanted=(group.mask & (1<<period))!=0;
                if(wanted==group.present)continue;
                if(wanted)
                {
                    if(!Add(group,continuous,eye,forward))pending=true;
                }
                else if(InView(group.first,eye,forward) || group.second!=null && InView(group.second,eye,forward))
                    pending=true;
                else Remove(group);
            }
        }
    }
}
