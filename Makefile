.PHONY: test experiments go spark-gate

test:
	python -m pytest

experiments:
	python -m connect_lab.experiments

go:
	cd services/control-plane-go && go test ./...

spark-gate:
	python spark/connect-client/remote_session.py
