// Fixed pose follows OPOSSUM's folding mirror alignment experiment.
use nalgebra::Point2;
use opossum_core::{
    analyzers::{AnalyzerType, RayTraceConfig},
    core_optics::{OpticNode, node_attr::NodePositioning},
    degree,
    distributions::{energy::General2DGaussian, position::Hexapolar, spectral::LaserLines},
    joule, micrometer, millimeter, nanometer,
    nodes::{NodeGroup, SourcePort, SpotDiagram, ThinMirror},
    opm_document::{OpmDocument, optimization::RotationAxis},
    prelude::{CollimatedSrc, RayDataSource},
    utils::geom_transformation::Isometry,
};
type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

const PATH_MM: f64 = 100.0;
const NOMINAL_PITCH_DEG: f64 = 45.0;
const SIGMA_UM: f64 = 150.0;
const WAVELENGTH_NM: f64 = 1000.0;
const SEQUENCE_MRAD: [f64; 4] = [0., 1., -1., 0.];

fn laser() -> Result<RayDataSource> {
    let gaussian = General2DGaussian::new(
        joule!(1.),
        Point2::origin(),
        Point2::new(micrometer!(SIGMA_UM), micrometer!(SIGMA_UM)),
        1.,
        degree!(0.),
        false,
    )?;

    let sampling = Hexapolar::new(millimeter!(0.8), 80)?;
    let spectrum = LaserLines::new(vec![(nanometer!(WAVELENGTH_NM), 1.)])?;
    Ok(CollimatedSrc::new(sampling.into(), gaussian.into(), spectrum.into()).into())
}

struct Bench {
    doc: OpmDocument,
    mirror: uuid::Uuid,
    camera: uuid::Uuid,
}

fn fixed_detector() -> Result<Bench> {
    let mut group = NodeGroup::new("Fixed camera");
    let source = group.add_node(SourcePort::new("source"))?;
    let mirror = group.add_node(ThinMirror::new("steering"))?;
    let mut detector = SpotDiagram::new("camera")?;
    detector.set_positioning(NodePositioning::Absolute(Isometry::new(
        millimeter!(0., PATH_MM, PATH_MM),
        degree!(-90., 0., 0.),
    )?))?;
    let camera = group.add_node(detector)?;
    group.connect_nodes(source, "output_1", mirror, "input_1", millimeter!(PATH_MM))?;
    group.connect_nodes(mirror, "output_1", camera, "input_1", millimeter!(PATH_MM))?;
    let mut doc = OpmDocument::new(group);
    let mut config = RayTraceConfig::default();

    config.map_source(source, laser()?.into());
    doc.add_analyzer(AnalyzerType::RayTrace(config));
    Ok(Bench {
        doc,
        mirror,
        camera,
    })
}

fn aligned_pose(pitch_mrad: f64) -> Result<Isometry> {
    if !pitch_mrad.is_finite() {
        return Err("Pitch must be finite".into());
    }
    let mut pose = Isometry::identity();
    let pitch_deg = NOMINAL_PITCH_DEG + (pitch_mrad / 1000.).to_degrees();
    pose.set_rotation_of_axis(RotationAxis::Pitch, degree!(pitch_deg))?;
    Ok(pose)
}

fn run(angles: &[f64], label: &str) -> Result<()> {
    let Bench {
        mut doc,
        mirror,
        camera,
    } = fixed_detector()?;
    for (frame, &angle) in angles.iter().enumerate() {
        let pose = aligned_pose(angle)?;
        doc.scenery_mut()
            .with_node_attr_mut(mirror, |attr| attr.set_alignment(pose))?;
        doc.analyze_headless()?;
        write_hits(&doc, camera, label, frame, angle)?;
    }
    Ok(())
}

fn write_hits(
    doc: &OpmDocument,
    camera: uuid::Uuid,
    label: &str,
    frame: usize,
    angle: f64,
) -> Result<()> {
    let node = doc.scenery().node(camera)?;
    let rays = node
        .as_analyzable()
        .as_any()
        .downcast_ref::<SpotDiagram>()
        .and_then(SpotDiagram::transformed_rays)
        .ok_or("missing detector rays")?;
    for ray in rays.iter().filter(|r| r.valid()) {
        // Camera columns run along detector-local y.
        let p = ray.position();
        println!(
            "{label},{frame},{angle},{},{},{}",
            p.y.get::<uom::si::length::micrometer>(),
            p.x.get::<uom::si::length::micrometer>(),
            ray.energy().get::<uom::si::energy::joule>()
        );
    }
    Ok(())
}

fn main() -> Result<()> {
    println!("scene,frame,mrad,x_um,y_um,joules");
    let args = std::env::args()
        .skip(1)
        .map(|arg| arg.parse())
        .collect::<std::result::Result<Vec<f64>, _>>()?;
    if !args.is_empty() {
        return run(&args, "command");
    }
    let sequence = SEQUENCE_MRAD;
    run(&sequence, "reuse")?;
    run(&sequence, "repeat")?;
    for (index, angle) in sequence.iter().enumerate() {
        run(&[*angle], &format!("fresh{index}"))?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn rejects_nonfinite_pitch() {
        assert!(aligned_pose(f64::NAN).is_err());
    }
}
