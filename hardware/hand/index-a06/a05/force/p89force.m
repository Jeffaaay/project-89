function p89force()
% P89 A05 nominal force benchmark. MATLAB / GNU Octave, no toolbox.
% Run p89force from this directory. SI internally. Positive flexion about +Y.
% All postures have zero ABD. Fixed contact force direction, no free moment.
w=wuji_input();
w.ratio=[104 52 52 52]; w.rated=[3 1.2 1.2 1.2]*1e-3; w.peak=[10.5 4.2 4.2 4.2]*1e-3;
w.names={'MCP','ABD','PIP','DIP'}; w.rad=[3.875 2.6 2.6 2.6]*1e-3;
base=fileparts(mfilename('fullpath'));
cases={}; torques=[]; rods=[];
s=fopen(fullfile(base,'force.csv'),'w');
fprintf(s,['pose,mcp_deg,pip_deg,dip_deg,push,lead_mm,g_sign,scenario,eta,F_N,binding,',...
 'arm_MCP_mm,arm_ABD_mm,arm_PIP_mm,arm_DIP_mm,G_MCP_mNm,G_ABD_mNm,G_PIP_mNm,G_DIP_mNm,',...
 'tau_MCP_mNm,tau_ABD_mNm,tau_PIP_mNm,tau_DIP_mNm,max_worm_N,link_N,link_12N_N,max_worm_12N_N\n']);
poses={'flat','bottom','arch','curl','hook','side'};
sc={'rated','instant','rated_50','instant_50','xml_torque','xml_pd'};
for i=1:size(w.angles,1)
    [P,C,T,q]=frames(w,i); f=w.dirs(i,:); ax=repmat([0 1 0],4,1);
    ax(2,:)=[sin(q(1)) 0 cos(q(1))];
    J=zeros(1,4); G=J;
    for j=1:4
        J(j)=dot(ax(j,:),cross(T-P(j,:),f));
        for k=j:5
            G(j)=G(j)+dot(ax(j,:),cross(C(k,:)-P(j,:),[0 0 9.80665*w.m(k)]));
        end
    end
    lever=0.00265*abs(cos(q(1)-pi/12)); % parallel rod horizontal
    if i==1 || i==5
        for demandF=[.6 3 12]
            req=abs(G+J*demandF);
            cases{end+1}=sprintf('%s_%gN',poses{i},demandF);
            torques(end+1,:)=req([1 3 4])*1000;
            rods(end+1)=req(1)/lever;
        end
    end
    mech=50*w.rad; mech(1)=min(mech(1),50*lever); % hypothetical only
    direction='-Z'; if i==6, direction='+Y'; end
    for gs=[1 0 -1]
        for mode=1:6
            etas=[.628 .809]; if mode>4, etas=0; end
            for eta=etas
                if mode<=4
                    motor=w.rated; if mod(mode,2)==0, motor=w.peak; end
                    hi=motor.*w.ratio*eta;
                    if mode>=3, hi=min(hi,mech); end
                    lo=-hi;
                else
                    hi=w.cap; lo=-hi;
                    if mode==6
                        hi=min(hi,w.kp.*(w.range(:,2)'-q));
                        lo=max(lo,w.kp.*(w.range(:,1)'-q));
                    end
                end
                g=G*gs;
                % Intersect lo <= g+J*F <= hi with F>=0.
                assert(all(g>=lo & g<=hi));
                lim=inf(1,4);
                for j=1:4
                    if J(j)>1e-12, lim(j)=(hi(j)-g(j))/J(j);
                    elseif J(j)<-1e-12, lim(j)=(lo(j)-g(j))/J(j); end
                end
                [F,b]=min(lim); tau=g+J*F; demand=g+J*12;
                loads=[NaN NaN NaN NaN];
                if mode<5
                    loads=[max(abs(tau)./w.rad) abs(tau(1))/lever abs(demand(1))/lever max(abs(demand)./w.rad)];
                end
                fprintf(s,'%s,%.10g,%.10g,%.10g,%s,%.10g,%d,%s,%.4g,%.12g,%s',poses{i},w.angles(i,:),direction,w.lead(i)*1000,gs,sc{mode},eta,F,w.names{b});
                fprintf(s,',%.12g',[J*1000 g*1000 tau*1000 loads]); fprintf(s,'\n');
            end
        end
    end
end
fclose(s);
kfile=fopen(fullfile(base,'key.csv'),'w');
fprintf(kfile,['Hz,g_sign,eta,nominal_N,peak_key_N,MCP_pk_mNm,PIP_pk_mNm,DIP_pk_mNm,MCP_rms_mNm,PIP_rms_mNm,DIP_rms_mNm,',...
   'max_repeated_N,repeat_limit,max_peak_only_N,peak_limit,rod_max_N,max_worm_N\n']);
for hz=[1 8]
    d=stroke(w,hz);
    for gs=[1 0 -1]
        for eta=[.628 .809]
            b=d.inertia+gs*d.gravity+d.bottom.*d.arm; slope=d.shape.*d.arm;
            limits=[w.peak([1 3 4]) w.rated([1 3 4])];
            names={'MCP_peak','PIP_peak','DIP_peak','MCP_rms','PIP_rms','DIP_rms'};
            for test=1:2
                lower=0; upper=20; count=6; if test==2, count=3; end
                for it=1:30
                    x=(lower+upper)/2;
                    mt=stats(b+slope*x,d.speed,eta,w);
                    frac=mt./limits;
                    [worst,idx]=max(frac(1:count));
                    if worst<=1, lower=x; else, upper=x; end
                end
                best(test)=lower; binding{test}=names{idx};
            end
            for F=[.6 3]
                out=b+F*slope; mt=stats(out,d.speed,eta,w);
                rod=max(abs(out(:,1))./(.00265*cos(d.angle-pi/12)));
                if gs==1 && eta==.628
                    cases{end+1}=sprintf('key_%dHz_%gN',hz,F);
                    torques(end+1,:)=max(abs(out),[],1)*1000;
                    rods(end+1)=rod;
                end
                thrust=max(max(bsxfun(@rdivide,abs(out),w.rad([1 3 4]))));
                fprintf(kfile,'%d,%d,%.4g,%.4g,%.12g',hz,gs,eta,F,max(d.bottom+F*d.shape));
                fprintf(kfile,',%.12g',mt*1000);
                fprintf(kfile,',%.12g,%s,%.12g,%s,%.12g,%.12g\n',best(1),binding{1},best(2),binding{2},rod,thrust);
            end
        end
    end
end
fclose(kfile);
headcheck(base,cases,torques,rods);
fprintf('p89force: 180 static rows, 24 prescribed strokes.\n');
end

function [P,C,T,q]=frames(w,i)
q=w.angles(i,[1 1 2 3])*pi/180; q(2)=0;
a=cumsum(q); a(5)=a(4);
rel=[-.0145 0 -.0012;.0145 0 .0012;.0376 0 0;.0295 0 0;0 0 0];
P=zeros(5,3);C=P;
for j=1:5
    if j==1, P(j,:)=rel(1,:);
    else, P(j,:)=P(j-1,:)+turn(rel(j,:),a(j-1)); end
    C(j,:)=P(j,:)+turn(w.cm(j,:),a(j));
end
T=P(5,:)+turn(w.pad(i,:),a(5));
end
function y=turn(x,q)
y=[x(1)*cos(q)+x(3)*sin(q), x(2), -x(1)*sin(q)+x(3)*cos(q)];
end

function d=stroke(w,hz)
[P,C,T,~]=frames(w,1); L=T(1)-P(1,1); h=T(3)-P(1,3);
Q=asin((.01017-h)/hypot(L,h))+atan2(h,L);
t=(0:6399)'/6400; u=max(0,min(1,min(t,.8-t)/.3));
q=Q*u.^3.*(10+u.*(-15+6*u)); v=Q*30*u.^2.*(1-u).^2.*sign(.4-t)*hz/.3;
a=Q*60*u.*(1-u).*(1-2*u)*(hz/.3)^2; c=cos(q); s=sin(q);
z=L*s+h*(1-c); vel=(L*c+h*s).*v;
d.angle=q; d.speed=v;
d.shape=min(1,max(0,z/.0001)).*min(1,max(.5,1+.5*(vel+.005)/.010));
d.bottom=3000*max(z-.010,0)+3*max(vel,0).*(z>.010);
jj=[1 3 4];
for i=1:3
    j=jj(i); k=j:5; m=w.m(k);
    dx=C(k,1)-P(j,1); dz=C(k,3)-P(j,3); rx=C(k,1)-P(1,1); rz=C(k,3)-P(1,3);
    d.inertia(:,i)=a*(sum(w.I(k))+m*(dx.*rx+dz.*rz))+v.^2*(m*(dx.*rz-dz.*rx));
    d.gravity(:,i)=-9.80665*(c*(m*dx)+s*(m*dz));
    d.arm(:,i)=c*(T(1)-P(j,1))+s*(T(3)-P(j,3));
end
end
function r=stats(output,speed,eta,w)
motor=bsxfun(@rdivide,output,w.ratio([1 3 4])*eta);
back=output(:,1).*speed<0; motor(back,1)=motor(back,1)*eta^2;
r=[max(abs(motor),[],1) sqrt(mean(motor.^2,1))];
end

function headcheck(base,cases,T,rods)
% N, mm and MPa. Frictionless D contact, elastic perimeter weld group,
% and smooth round monolithic shaft are alternatives, not additive paths.
r=.94; h=.68; b=sqrt(r^2-h^2); phi=acos(h/r);
arc=2*r*(pi-phi); len=arc+2*b;
cz=2*b*(h-r)/len;
Jline=r^2*arc+2*(b^3/3+h^2*b)-len*cz^2;
weldZ=Jline/hypot(b,h-cz);
roundZ=pi*r^3/2;
coarse=prandtl(r,h,24); middle=prandtl(r,h,48); Dsect=prandtl(r,h,80);
circ=prandtl(r,r,48);
assert(abs(circ/roundZ-1)<.02 && abs(Dsect/middle-1)<.02);
fprintf('D section (mm^3) %.6f / %.6f / %.6f, round FE %.6f vs exact %.6f, weld Z/a %.6f mm^2\n',coarse,middle,Dsect,circ,roundZ,weldZ);
axes={'MCP','PIP','DIP'}; widths=[1.17 .96 .96]; pin=1.044;
f=fopen(fullfile(base,'head.csv'),'w');
fprintf(f,['load,axis,joint_mNm,D_min_max_pressure_MPa,D_section_MPa,round_one_piece_MPa,',...
 'weld1_012_MPa,weld1_020_MPa,weld1_030_MPa,weld2_012_MPa,weld2_020_MPa,weld2_030_MPa,',...
 'link_N,pin_single_shear_MPa,crank_bearing_MPa\n']);
wz=weldZ*[.12 .20 .30 .24 .40 .60];
for k=1:numel(cases)
    for j=1:3
        t=T(k,j);
        mech=[NaN NaN NaN];
        if j==1, mech=rods(k)*[1 4/(pi*pin^2) 1/(pin*.80)]; end
        fprintf(f,'%s,%s',cases{k},axes{j});
        fprintf(f,',%.10g',[t 2*t/(widths(j)*b*b) t/Dsect t/roundZ t./wz mech]); fprintf(f,'\n');
    end
end
fclose(f);
f=fopen(fullfile(base,'capacity.csv'),'w');
fprintf(f,['assumed_shear_MPa,round_shaft_mNm,D_shaft_mNm,weld1_012_mNm,weld1_020_mNm,weld1_030_mNm,',...
 'weld2_012_mNm,weld2_020_mNm,weld2_030_mNm,series1_012_mNm,series1_020_mNm,series1_030_mNm,',...
 'series2_012_mNm,series2_020_mNm,series2_030_mNm\n']);
for allow=[50 100 150 250 350]
    fprintf(f,'%g',allow);fprintf(f,',%.10g',allow*[roundZ Dsect wz min(wz,Dsect)]);fprintf(f,'\n');
end
fclose(f);
end
function Z=prandtl(r,h,n)
% Saint-Venant torsion, straight prismatic bar. Linear triangular FE.
% -Laplacian(psi)=2, zero at boundary. T=2*integral(psi), shear=|grad psi|.
a=acos(h/r); theta=pi/2-a+(0:6*n-1)*2*pi/(6*n);
if h<r
    theta=[pi/2-a+(0:2*n-1)*(2*a)/(2*n),pi/2+a+(0:4*n-1)*(2*pi-2*a)/(4*n)];
end
rad=min(r,h./max(sin(theta),1e-12)); nt=numel(theta);
x=[0;reshape((rad.*cos(theta))'*(1:n)/n,[],1)];
z=[0;reshape((rad.*sin(theta))'*(1:n)/n,[],1)];
j=(2:nt+1)'; k=j([2:end 1]);
tri=[ones(nt,1) j k];
ii=reshape(bsxfun(@plus,j,nt*(0:n-2)),[],1);
jj=reshape(bsxfun(@plus,k,nt*(0:n-2)),[],1);
tri=[tri;ii ii+nt jj+nt;ii jj+nt jj];
X=x(tri);Y=z(tri);
A=((X(:,2)-X(:,1)).*(Y(:,3)-Y(:,1))-(X(:,3)-X(:,1)).*(Y(:,2)-Y(:,1)))/2;
assert(all(A>0));
B=bsxfun(@rdivide,Y(:,[2 3 1])-Y(:,[3 1 2]),2*A);
C=bsxfun(@rdivide,X(:,[3 1 2])-X(:,[2 3 1]),2*A);
N=numel(x); K=sparse(N,N);
for i=1:3
    for j=1:3
        K=K+sparse(tri(:,i),tri(:,j),A.*(B(:,i).*B(:,j)+C(:,i).*C(:,j)),N,N);
    end
end
rhs=accumarray(tri(:),repmat(2*A/3,3,1),[N,1]);
u=zeros(N,1);free=1:(N-nt);
u(free)=K(free,free)\rhs(free);
Z=(rhs'*u)/max(hypot(sum(B.*u(tri),2),sum(C.*u(tri),2)));
end
