#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <libimobiledevice/libimobiledevice.h>
#include <libimobiledevice/sbservices.h>
#include <plist/plist.h>
int main(int argc,char **argv){
 if(!((argc==2 && (!strcmp(argv[1],"read") || !strcmp(argv[1],"write"))) || (argc==3 && !strcmp(argv[1],"icon")))){fprintf(stderr,"usage: bridge read|write|icon BUNDLE_ID\n");return 2;}
 idevice_t d=NULL; sbservices_client_t c=NULL; plist_t p=NULL; int rc=1; char *xml=NULL; uint32_t n=0; uint64_t pngsize=0;
 if(idevice_new(&d,NULL)!=IDEVICE_E_SUCCESS){fprintf(stderr,"No USB iPhone found\n");goto done;}
 int e=sbservices_client_start_service(d,&c,"iphone-layout"); if(e){fprintf(stderr,"SpringBoard service failed: %d\n",e);goto done;}
 if(!strcmp(argv[1],"icon")){
 e=sbservices_get_icon_pngdata(c,argv[2],&xml,&pngsize);if(e||!xml||fwrite(xml,1,pngsize,stdout)!=pngsize)goto done;
 }else if(!strcmp(argv[1],"read")){
 e=sbservices_get_icon_state(c,&p,"2");if(e||!p){fprintf(stderr,"Read failed: %d\n",e);goto done;}
 plist_to_xml(p,&xml,&n);if(!xml || fwrite(xml,1,n,stdout)!=n)goto done;
 }else{
 size_t cap=65536,len=0;xml=malloc(cap);if(!xml)goto done;int ch;
 while((ch=getchar())!=EOF){if(len>=16*1024*1024){fprintf(stderr,"Input too large\n");goto done;}if(len==cap){cap*=2;char *q=realloc(xml,cap);if(!q)goto done;xml=q;}xml[len++]=(char)ch;}
 plist_from_xml(xml,(uint32_t)len,&p);if(!p || plist_get_node_type(p)!=PLIST_ARRAY){fprintf(stderr,"Invalid layout array\n");goto done;}
 e=sbservices_set_icon_state(c,p);if(e){fprintf(stderr,"Write failed: %d\n",e);goto done;}
 }
 rc=0;
 done:free(xml);if(p)plist_free(p);if(c)sbservices_client_free(c);if(d)idevice_free(d);return rc;
}
