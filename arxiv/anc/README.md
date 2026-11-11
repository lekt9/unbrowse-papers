# The route-coin model

`coins.qnt` is the Quint specification of the route-coin contracts and the client's rank that the paper's
evaluation reports. Module `coins_current` is the design; the other modules switch one open choice each.
It needs Quint 0.33.1 (`npm i -g @informalsystems/quint@0.33.1`).

    ./check.sh                                    # every result; hours at the defaults
    SAMPLES=2000 STEPS=20 ./check.sh              # the sizes of the run the paper reports
    quint test --main coins_current --match '^n_' coins.qnt     # the 21 scenarios of the current design
    echo selection_report | quint -r coins.qnt::coins_current   # print one scenario's numbers

`check.sh` prints one line per result and marks any unexpected one. Random simulation samples bounded traces:
it is not a proof and not exhaustive model checking.
