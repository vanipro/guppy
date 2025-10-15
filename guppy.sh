#!/bin/bash

export DISPLAY=:0
xhost +localhost   

docker run -it --rm --name guppy --net=host \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    -v $HOME:/Users/ivan \
    -w /Users/ivan/Developer/guppy \
    guppy



# #!/bin/bash
#
# export DISPLAY=:0
# xhost + 127.0.0.1
#
# docker run -it --name guppy  --net=host\
#     -e DISPLAY=host.docker.internal:0 \
#     -e QT_X11_NO_MITSHM=1 \
#     -v /tmp/.X11-unix:/tmp/.X11-unix \
#     -v $HOME:/Users/ivan \
#     -w /Users/ivan/Developer/guppy \
# 	guppy
