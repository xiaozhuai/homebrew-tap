class Appsideload < Formula
  desc "Generate iOS provisioning profiles, re-sign IPAs, and install them on devices"
  homepage "https://github.com/xiaozhuai/AppSideload"
  url "https://github.com/xiaozhuai/AppSideload/releases/download/v0.1.3/appsideload.tar.gz"
  sha256 "c431b42efc859b2aa506c468df9d5d963e177cdb305f5a958c148f14b679f6c8"
  head "https://github.com/xiaozhuai/AppSideload.git", branch: "master"

  livecheck do
    url :stable
    strategy :github_latest
  end

  depends_on "ios-deploy"
  depends_on :macos
  depends_on :xcode

  def install
    bin.install "AppSideload"
  end

  test do
    assert_match "--provision-output", shell_output("#{bin}/AppSideload --help")
  end
end
